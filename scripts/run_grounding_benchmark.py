# -*- coding: utf-8 -*-
"""
run_grounding_benchmark.py — run the 30-question ISO/IEC 17025 benchmark under each
grounding condition, all within n_ctx = 4096 (Study 1 / IMSA 9893).

Conditions:
    C0  baseline       : no context
    C1  skill          : the ~900-token metrologySkill block (= paper's Condition B)
    C2  raw_rag        : top-k chunks from raw/ documents (blind 200-word chunks), capped at TOKEN_BUDGET
    C2H raw_rag_heading: same as C2 but retrieves from index_raw_h (clause/heading-aware chunks)
    C3  wiki_rag       : top-k chunks from curated wiki/ pages, capped at TOKEN_BUDGET
    C4  wiki_rag_skill : skill block + wiki chunks (optional; capped at COMBINED budget)

Prereqs: LM Studio Local Server running with CHAT_MODEL and EMBED_MODEL loaded;
         `python build_index.py` already run.

    python run_grounding_benchmark.py                 # C0,C1,C2,C3
    python run_grounding_benchmark.py --conditions C0 C1 C3
    python run_grounding_benchmark.py --with-c4
"""
import os, re, csv, json, time, argparse
import rag_common as rc
from rag_query import retrieve, retrieve_hybrid

SYS_BASE = ("You are a laboratory accreditation consultant specializing in ISO/IEC 17025:2017. "
            "Answer each question accurately in 2-4 sentences. Cite the specific clause number "
            "or document identifier where relevant. If unsure, say so rather than guessing.")
SYS_GROUNDED = SYS_BASE + ("\nUse the verified domain knowledge below; prefer it over your own "
                           "recollection.\n[DOMAIN KNOWLEDGE]\n{ctx}\n[/DOMAIN KNOWLEDGE]")

# --- Reasoning-mode + grounding-trust interventions (Study 3 / Combined Run Plan, Block R) ---
# reason_mode controls HOW the model reasons; trust_grounding controls how hard it defers to grounding.
# For Qwen3 (hybrid reasoning) the /think and /no_think control tokens toggle reasoning on the SAME
# weights, so the reasoning-mode factor needs only one model instead of a reasoning/non-reasoning pair.
REASON_TEMPLATES = {
    "free":  dict(sys_suffix="",
                  user_suffix="", qwen3="/think"),
    "answer_only": dict(sys_suffix=" Give only the final answer; do not show any step-by-step reasoning.",
                  user_suffix="", qwen3="/no_think"),
    "extract": dict(sys_suffix=(" First copy the exact clause number / document identifier and the relevant "
                                "sentence verbatim from the domain knowledge on a line starting 'GROUNDING:'. "
                                "Then give the final answer on a line starting 'ANSWER:'."),
                  user_suffix="", qwen3="/think"),
    "verify": dict(sys_suffix=(" After drafting your answer, verify it against the domain knowledge; if the "
                               "clause number or document identifier disagrees, correct it before finalizing."),
                  user_suffix="", qwen3="/think"),
}
TRUST_SUFFIX = (" The domain knowledge provided is authoritative and verified: when it states a clause "
                "number, document identifier, or threshold, use that exact value and do not override it "
                "with your own recollection.")


ABSTAIN_SUFFIX = (" If the provided knowledge is insufficient to answer precisely, reply exactly "
                  "'INSUFFICIENT INFORMATION' rather than guessing.")


def apply_interventions(system, uprompt, cond, reason_mode, trust_grounding, model,
                        allow_abstention=False):
    """Layer the grounding-trust sentence (only when grounding is present), optional abstention,
    and the reasoning-mode template onto the prompt. Returns (system, uprompt)."""
    if trust_grounding and cond != "C0":
        system = system + TRUST_SUFFIX
    if allow_abstention:
        system = system + ABSTAIN_SUFFIX
    tmpl = REASON_TEMPLATES.get(reason_mode, REASON_TEMPLATES["free"])
    system = system + tmpl["sys_suffix"]
    uprompt = uprompt + tmpl["user_suffix"]
    if "qwen3" in model.lower() and tmpl["qwen3"]:          # hybrid-reasoning control token
        uprompt = uprompt + " " + tmpl["qwen3"]
    return system, uprompt


# ---- Study 4/5 data resolution: alternate skills, question sets, errors, standards, languages ----
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def _must_read(path, what):
    if not os.path.exists(path):
        raise FileNotFoundError(f"{what} not found: {path}\n  -> create this file first "
                                f"(see Study5/Combined_Run_Plan). Code is ready; data is missing.")
    return open(path, encoding="utf-8").read()


def _strip_frontmatter(md):
    if md.startswith("---"):
        end = md.find("\n---", 3)
        if end != -1:
            return md[end + 4:].lstrip()
    return md


def _approx_trim(text, max_tokens):
    """Trim to ~max_tokens (rc.approx_tokens = chars/3.3), cutting at a line boundary."""
    max_chars = int(max_tokens * 3.3)
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rsplit("\n", 1)[0]


def _parse_qset(md):
    """Parse 'Q01: ...' / 'R01: ...' lines into [(id, text)]."""
    import re
    return [(qid, t.strip()) for qid, t in re.findall(r"^([QR]\d{2}):\s*(.+)$", md, re.M)]


def resolve_skill_block(default_block, skill_size, standard, lang_skill):
    """Return the skill/grounding block for C1 under the requested variant."""
    if standard != "iso17025":
        return _strip_frontmatter(_must_read(os.path.join(DATA_DIR, f"{standard}_skill.md"),
                                             f"skill file for {standard}"))
    if lang_skill == "th":
        return _strip_frontmatter(_must_read(os.path.join(DATA_DIR, "skill_th.md"), "Thai skill file"))
    if skill_size in ("900", "default"):
        return default_block
    prod = _strip_frontmatter(_must_read(os.path.join(rc.SKILL_DIR, "metrologySkill.md"),
                                         "production skill file"))
    if skill_size == "full":
        return prod
    return _approx_trim(prod, int(skill_size))      # dose-response: 200 / 450 / 1800 ...


def load_question_set(qset, standard, lang_query):
    if standard != "iso17025":
        return _parse_qset(_must_read(os.path.join(DATA_DIR, f"{standard}_questions.md"),
                                      f"question set for {standard}"))
    if lang_query == "th":
        return _parse_qset(_must_read(os.path.join(DATA_DIR, "questions_th.md"), "Thai question set"))
    if qset in ("main", "", None):
        return rc.load_questions()
    return _parse_qset(_must_read(os.path.join(DATA_DIR, f"questions_{qset}.md"),
                                  f"question set '{qset}'"))


def inject_errors(skill_block, spec_name):
    """Apply planted errors from data/errorspec_<name>.json ([{find,replace}, ...]). Returns
    (mutated_block, applied_list)."""
    spec = json.loads(_must_read(os.path.join(DATA_DIR, f"errorspec_{spec_name}.json"),
                                 f"error spec '{spec_name}'"))
    applied = []
    for e in spec:
        if e["find"] in skill_block:
            skill_block = skill_block.replace(e["find"], e["replace"])
            applied.append(e)
    return skill_block, applied


def reposition_grounding(system, uprompt, pos):
    """skill-pos 'end' moves the [DOMAIN KNOWLEDGE] block from the system prompt to the tail of the
    user prompt (primacy/recency test). 'start' = leave in system (default)."""
    if pos != "end" or "[DOMAIN KNOWLEDGE]" not in system:
        return system, uprompt
    head, _, rest = system.partition("[DOMAIN KNOWLEDGE]")
    block, _, tail = rest.partition("[/DOMAIN KNOWLEDGE]")
    new_system = (head.rstrip() + tail).strip()
    new_user = uprompt + "\n\n[DOMAIN KNOWLEDGE]" + block + "[/DOMAIN KNOWLEDGE]"
    return new_system, new_user


# ---- C4 family (skill + wiki): relevant once the context limit is lifted (Study 2/4) ----
ROUTE_PROBE = (" If the knowledge above lacks the specific clause or document needed to answer, reply "
               "exactly 'NEED_RETRIEVAL' and nothing else.")


def _dedup_against(wiki_ctx, skill_block):
    """Non-redundant C4: drop retrieved lines whose words are mostly already in the skill block,
    isolating 'new information' gain from 'more tokens'."""
    skill_words = set(re.findall(r"[a-z0-9.]+", skill_block.lower()))
    kept = []
    for line in wiki_ctx.splitlines():
        words = re.findall(r"[a-z0-9.]+", line.lower())
        if not words:
            kept.append(line); continue
        overlap = sum(1 for w in words if w in skill_words) / len(words)
        if overlap < 0.6:
            kept.append(line)
    return "\n".join(kept)


def _apply_conflict(system, source, spec_name):
    """Conflicting-source C4: plant an errorspec error into ONE provided source (skill vs retrieved)
    so the two sources disagree — tests which source the model trusts. Returns (system, applied)."""
    marker = "[ADDITIONAL RETRIEVED CONTEXT]"
    if marker not in system:                       # single-source grounding -> corrupt all of it
        return inject_errors(system, spec_name)
    head, _, tail = system.partition(marker)
    if source == "skill":
        head, applied = inject_errors(head, spec_name)
    else:                                          # 'wiki' = the retrieved half
        tail, applied = inject_errors(tail, spec_name)
    return head + marker + tail, applied


def invoke(system, uprompt, model, capture, max_tokens):
    """One model call; returns (raw, reasoning, finish_reason)."""
    try:
        if capture:
            return rc.chat(system, uprompt, model=model, max_tokens=max_tokens, return_reasoning=True)
        return rc.chat(system, uprompt, model=model, max_tokens=max_tokens), "", ""
    except Exception as e:
        return f"<ERROR: {e}>", "", "error"


# C4 = full skill block (= C1) + wiki retrieval at the parity budget (= C3), layered.
# Total injected ~= 2x parity (~2.3k tokens) -> still well within n_ctx=4096.


def build_context(cond, question, skill_block, budget, raw_coll="index_raw", clause_boost=0.15):
    """Return (system_prompt, hits_list). `budget` = token cap for retrieved grounding,
    set to the skill block's own size so C2/C3 are matched to C1 by construction (parity),
    or overridden via --budget (e.g. 1500) for the within-4096 scaling test."""
    tk = max(8, budget // 100)   # scale candidate pool so wiki (~130 tok/chunk) can fill a larger budget
    if cond == "C0":
        return SYS_BASE, []
    if cond == "C1":
        return SYS_GROUNDED.format(ctx=skill_block), [{"source": "metrologySkill", "id": "skill"}]
    if cond == "C2":
        ctx, hits = retrieve(question, raw_coll, budget, top_k=tk)
        return SYS_GROUNDED.format(ctx=ctx), hits
    if cond == "C2H":                      # raw RAG with heading-aware chunking (index_raw_h)
        ctx, hits = retrieve(question, "index_raw_h", budget, top_k=tk)
        return SYS_GROUNDED.format(ctx=ctx), hits
    if cond == "C3":
        ctx, hits = retrieve(question, "index_wiki", budget, top_k=tk)
        return SYS_GROUNDED.format(ctx=ctx), hits
    if cond == "C3P":                      # C3+ fix: clause-aware wiki index + clause-boost retrieval
        ctx, hits = retrieve_hybrid(question, "index_wiki_clause", budget, top_k=tk,
                                    clause_boost=clause_boost)
        return SYS_GROUNDED.format(ctx=ctx), hits
    if cond in ("C4", "C4DEDUP", "C4C"):
        # skill block (= C1) + wiki retrieval (= C3), layered. Fair once the parity cap is lifted
        # (Study 2). C4DEDUP drops chunks redundant with the skill; C4C gets a planted source conflict
        # applied in the run loop. C4R (routed) is handled in the loop, not here.
        wiki_ctx, hits = retrieve(question, "index_wiki", budget, top_k=tk)
        if cond == "C4DEDUP":
            wiki_ctx = _dedup_against(wiki_ctx, skill_block)
        ctx = skill_block + "\n\n[ADDITIONAL RETRIEVED CONTEXT]\n" + wiki_ctx
        return SYS_GROUNDED.format(ctx=ctx), [{"source": "metrologySkill", "id": "skill"}] + hits
    raise ValueError(cond)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--conditions", nargs="+", default=["C0", "C1", "C2", "C3"])
    ap.add_argument("--with-c4", action="store_true")
    ap.add_argument("--model", default=rc.CHAT_MODEL)
    ap.add_argument("--tag", default="", help="run label (e.g. rep1) added to filenames and CSV")
    ap.add_argument("--budget", type=int, default=0,
                    help="override RAG grounding token budget (default 0 = skill-block size, i.e. parity). "
                         "Use e.g. --budget 1500 for the within-4096 scaling test (affects C2/C3/C4 only).")
    ap.add_argument("--raw-collection", default="index_raw",
                    help="raw index for C2 (use index_raw_h for the heading-aware chunking test)")
    ap.add_argument("--clause-boost", type=float, default=0.15,
                    help="additive clause-match bonus for C3P (cosine scale). 0.10-0.20 = tie-breaker "
                         "that promotes the right section without evicting good chunks; ~2.0 overrides "
                         "dense ranking (the un-tuned first C3P run) and caused regressions.")
    ap.add_argument("--capture-reasoning", action="store_true",
                    help="also record the model's chain-of-thought (reasoning_content / <think>) "
                         "and finish_reason, for reasoning models like DeepSeek-R1")
    ap.add_argument("--max-tokens", type=int, default=rc.ANSWER_MAX_TOKENS,
                    help="output token budget (raise for reasoning capture so CoT is not truncated, "
                         "e.g. 2500; the total still lives inside n_ctx=4096)")
    ap.add_argument("--reason-mode", default="free",
                    choices=["free", "answer_only", "extract", "verify"],
                    help="how the model reasons (Study 3 Factor A). free=baseline CoT; answer_only "
                         "suppresses reasoning (Qwen3: /no_think); extract=quote-then-answer; "
                         "verify=answer-then-check against grounding.")
    ap.add_argument("--trust-grounding", action="store_true",
                    help="append the prefer-grounding instruction (Study 3 Factor B): treat the injected "
                         "domain knowledge as authoritative and do not override its clause/doc numbers.")
    # Study 2 (context) / Study 5 (robustness + generalization) plumbing
    ap.add_argument("--n-ctx", type=int, default=4096,
                    help="context window the model is LOADED at in LM Studio (Study 2 sweep). Recorded in "
                         "the manifest; load the model at this n_ctx before running.")
    ap.add_argument("--skill-size", default="900",
                    help="C1 grounding size (Study 5 A1 dose-response): 900=default block, full=production "
                         "metrologySkill.md (C1-full), or a token count (200/450/1800) to trim the full file.")
    ap.add_argument("--skill-pos", default="start", choices=["start", "end"],
                    help="Study 5 A4: place the [DOMAIN KNOWLEDGE] block in the system prompt (start) or at "
                         "the end of the user prompt (end) — primacy/recency test.")
    ap.add_argument("--allow-abstention", action="store_true",
                    help="Study 5 A3: permit 'INSUFFICIENT INFORMATION' instead of a guess (calibration).")
    ap.add_argument("--question-set", default="main",
                    help="Study 5: 'main'=30-Q benchmark, or a set name loaded from data/questions_<set>.md "
                         "(e.g. R01-R10, errsubset, conflictset).")
    ap.add_argument("--inject-error", default="",
                    help="Study 5 A2: plant errors into C1 from data/errorspec_<name>.json (adversarial "
                         "grounding); records which substitutions were applied.")
    ap.add_argument("--standard", default="iso17025",
                    help="Study 5 B1 cross-standard: iso17025 (default) or iso17020/iso9001 -> loads "
                         "data/<standard>_skill.md + data/<standard>_questions.md.")
    ap.add_argument("--lang-query", default="en", choices=["en", "th"],
                    help="Study 5 B2: question language (th -> data/questions_th.md).")
    ap.add_argument("--lang-skill", default="en", choices=["en", "th"],
                    help="Study 5 B2: skill-file language (th -> data/skill_th.md).")
    ap.add_argument("--conflict-source", default="none", choices=["none", "skill", "wiki"],
                    help="C4-family conflict test: plant an errorspec error into the skill or the "
                         "retrieved (wiki) source so the two disagree (which source does the model "
                         "trust?). C4C defaults to 'wiki' when this is left 'none'.")
    args = ap.parse_args()
    conditions = args.conditions + (["C4"] if args.with_c4 else [])

    questions = load_question_set(args.question_set, args.standard, args.lang_query)
    skill_block = resolve_skill_block(rc.load_skill_block(), args.skill_size, args.standard, args.lang_skill)
    injected_errors = []
    if args.inject_error:
        skill_block, injected_errors = inject_errors(skill_block, args.inject_error)
        print(f"adversarial grounding: planted {len(injected_errors)} error(s) into C1")
    assert questions, "No questions resolved (check --question-set / --standard / --lang-query)"
    assert skill_block, "No skill block resolved (check --skill-size / --standard / --lang-skill)"
    # Budget parity: cap retrieved grounding (C2/C3) at the skill block's own measured size.
    parity = rc.approx_tokens(skill_block)
    budget = args.budget if args.budget else parity
    print(f"{len(questions)} questions | conditions: {conditions} | model: {args.model} | raw={args.raw_collection}")
    if args.budget:
        print(f"skill block ~{parity} tokens (C1 fixed) -> RAG grounding budget OVERRIDDEN to {budget} tokens "
              f"(scaling test; C1 unchanged, C2/C3 get more room)")
    else:
        print(f"skill block ~{budget} tokens -> RAG grounding capped at the same budget (parity)")

    stamp = time.strftime("%Y%m%d_%H%M%S")
    safe_model = "".join(c if c.isalnum() else "-" for c in args.model)
    tag = f"_{args.tag}" if args.tag else ""
    jsonl_path = os.path.join(rc.OUT_DIR, f"run_{stamp}_{safe_model}{tag}.jsonl")
    score_path = os.path.join(rc.OUT_DIR, f"scoring_{stamp}_{safe_model}{tag}.csv")

    jf = open(jsonl_path, "w", encoding="utf-8")
    sf = open(score_path, "w", newline="", encoding="utf-8-sig")
    sw = csv.writer(sf)
    sw.writerow(["model", "run_tag", "condition", "q_id", "question", "answer",
                 "cited_docs", "cited_clauses", "retrieved_sources", "ctx_tokens",
                 "score_0_4", "grader", "note"])

    for cond in conditions:
        print(f"\n=== {cond} ===")
        for qid, qtext in questions:
            base_u = f"Using the domain knowledge if provided, answer:\n{qid}: {qtext}"
            reasoning, finish, routed = "", "", ""
            if cond == "C4R":
                # selective retrieval: answer from the skill first; retrieve ONLY if it is insufficient
                s1, hits = build_context("C1", qtext, skill_block, budget,
                                         raw_coll=args.raw_collection, clause_boost=args.clause_boost)
                s1 = s1 + ROUTE_PROBE
                s1, u1 = apply_interventions(s1, base_u, "C1", args.reason_mode, args.trust_grounding,
                                             args.model, allow_abstention=args.allow_abstention)
                s1, u1 = reposition_grounding(s1, u1, args.skill_pos)
                r1, rsn1, fin1 = invoke(s1, u1, args.model, args.capture_reasoning, args.max_tokens)
                if "NEED_RETRIEVAL" in (r1 or "").upper():
                    system, hits = build_context("C4", qtext, skill_block, budget,
                                                 raw_coll=args.raw_collection, clause_boost=args.clause_boost)
                    system, uprompt = apply_interventions(system, base_u, "C4", args.reason_mode,
                                                          args.trust_grounding, args.model,
                                                          allow_abstention=args.allow_abstention)
                    system, uprompt = reposition_grounding(system, uprompt, args.skill_pos)
                    raw, reasoning, finish = invoke(system, uprompt, args.model,
                                                    args.capture_reasoning, args.max_tokens)
                    routed = "retrieved"
                else:
                    system, uprompt, raw, reasoning, finish, routed = s1, u1, r1, rsn1, fin1, "skill_only"
            else:
                system, hits = build_context(cond, qtext, skill_block, budget,
                                             raw_coll=args.raw_collection, clause_boost=args.clause_boost)
                system, uprompt = apply_interventions(system, base_u, cond, args.reason_mode,
                                                      args.trust_grounding, args.model,
                                                      allow_abstention=args.allow_abstention)
                system, uprompt = reposition_grounding(system, uprompt, args.skill_pos)
                csrc = "wiki" if (args.conflict_source == "none" and cond == "C4C") else args.conflict_source
                if csrc != "none" and cond.startswith("C4"):
                    system, _ = _apply_conflict(system, csrc, args.inject_error or "single")
                raw, reasoning, finish = invoke(system, uprompt, args.model,
                                                args.capture_reasoning, args.max_tokens)
            ctx_tokens = rc.approx_tokens(system) + rc.approx_tokens(uprompt)
            ans = rc.strip_reasoning(raw)          # drop <think>...</think> so we grade the FINAL answer
            srcs = "; ".join(h["source"] for h in hits)
            cites = rc.extract_citations(ans)
            cited_docs = "; ".join(cites["docs"])
            cited_clauses = "; ".join(cites["clauses"])
            rec = {"model": args.model, "run_tag": args.tag, "condition": cond, "q_id": qid,
                   "question": qtext, "answer": ans, "raw_answer": raw, "cited_docs": cites["docs"],
                   "cited_clauses": cites["clauses"], "hits": hits, "ctx_tokens": ctx_tokens,
                   "reasoning": reasoning, "reasoning_tokens": rc.approx_tokens(reasoning) if reasoning else 0,
                   "finish_reason": finish,
                   "reason_mode": args.reason_mode, "trust_grounding": bool(args.trust_grounding),
                   "n_ctx": args.n_ctx, "skill_size": args.skill_size, "skill_pos": args.skill_pos,
                   "standard": args.standard, "lang_query": args.lang_query, "lang_skill": args.lang_skill,
                   "routed": routed, "conflict_source": args.conflict_source}
            jf.write(json.dumps(rec, ensure_ascii=False) + "\n"); jf.flush()
            sw.writerow([args.model, args.tag, cond, qid, qtext, ans,
                         cited_docs, cited_clauses, srcs, ctx_tokens, "", "", ""])
            rtag = f", CoT~{rc.approx_tokens(reasoning)}tok{'/TRUNC' if finish=='length' else ''}" if args.capture_reasoning else ""
            print(f"  {qid}  ({len(hits)} src, ~{ctx_tokens} tok{rtag})  {ans[:60].replace(chr(10),' ')}...")

    jf.close(); sf.close()
    # run manifest
    with open(os.path.join(rc.OUT_DIR, f"manifest_{stamp}.json"), "w", encoding="utf-8") as mf:
        json.dump({"timestamp": stamp, "chat_model": args.model, "run_tag": args.tag,
                   "embed_model": rc.EMBED_MODEL, "n_ctx": args.n_ctx, "token_budget": budget,
                   "temperature": 0.0, "seed": rc.SEED, "top_p": rc.TOP_P, "top_k": rc.TOP_K,
                   "conditions": conditions, "n_questions": len(questions), "raw_collection": args.raw_collection,
                   "clause_boost": args.clause_boost,
                   "capture_reasoning": args.capture_reasoning, "max_tokens": args.max_tokens,
                   "reason_mode": args.reason_mode, "trust_grounding": bool(args.trust_grounding),
                   "skill_size": args.skill_size, "skill_pos": args.skill_pos,
                   "allow_abstention": bool(args.allow_abstention), "question_set": args.question_set,
                   "inject_error": args.inject_error, "injected_errors": injected_errors,
                   "standard": args.standard, "lang_query": args.lang_query, "lang_skill": args.lang_skill,
                   "conflict_source": args.conflict_source,
                   "lm_studio": rc.LM_STUDIO}, mf, indent=2)
    print(f"\nRaw outputs : {jsonl_path}")
    print(f"Scoring CSV : {score_path}  <- fill score_0_4 (rubric 0-4; second grader for inter-rater)")


if __name__ == "__main__":
    main()
