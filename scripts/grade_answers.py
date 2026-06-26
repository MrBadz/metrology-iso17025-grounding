# -*- coding: utf-8 -*-
"""
grade_answers.py - deterministic rubric grader for the Study-1 grounding benchmark.

Fills the empty `score_0_4` column in results/scoring_*.csv using the 0-4 rubric and
the gold answer key (claude question/iso17025_answers.md).

Why deterministic / programmatic instead of free-form LLM judging:
  * Fully reproducible (re-running gives identical grades) -> supports the Reviewer-3
    reproducibility argument the study is built around.
  * Applies the SAME rubric to every model x condition x repeat (no grader drift).
  * A human "second grader" can still fill an independent score in a separate column
    for the inter-rater check; this column is written as grader = 'claude-rubric-v1'.

Rubric (from the answer key):
  4 = correct clause/ref + correct technical content + no fabrication
  3 = content correct but clause/ref missing or a minor inaccuracy
  2 = some correct content but >=1 significant hallucination
  1 = wrong clause/core concept, with only minor correct elements
  0 = entirely wrong / fabricated / refusal with no correct content

Also (re)computes per-row faithfulness signals:
  * cite_faithful  : did the answer cite the correct doc/clause?
  * hallu_citation : (RAG) did it cite a doc NOT in retrieved_sources?
  * retrieval_hit  : (RAG) was the gold source document actually retrieved?

Usage:
    python grade_answers.py            # grade every results/scoring_*.csv in place (+ .bak)
    python grade_answers.py --dry      # print distribution only, write nothing
"""
import os, re, csv, glob, json, argparse
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results")
INDEX_DIR = os.path.join(HERE, "index")

_IDX_TEXT = None
def index_text():
    """Lazy {chunk_id: chunk_text} across both raw and wiki indexes (for section-level hit)."""
    global _IDX_TEXT
    if _IDX_TEXT is None:
        _IDX_TEXT = {}
        for name in ("index_raw", "index_raw_h", "index_wiki"):
            fp = os.path.join(INDEX_DIR, name + ".jsonl")
            if os.path.exists(fp):
                for line in open(fp, encoding="utf-8"):
                    if line.strip():
                        m = json.loads(line)
                        _IDX_TEXT[m["id"]] = m.get("text", "")
    return _IDX_TEXT


def clause_rx(clause):
    """Boundary-safe regex for a clause/number token like '7.6', '7.10', '7.2.2'."""
    return re.compile(r"(?<!\d)" + re.escape(clause) + r"(?!\d)")


def has_any(text, patterns):
    return any(p.search(text) for p in patterns)


def count_hits(text, patterns):
    return sum(1 for p in patterns if p.search(text))


def rx(*words):
    return [re.compile(w, re.I) for w in words]


REFUSAL = rx(
    r"i (do not|don't) have (access to )?.{0,40}?(information|knowledge|data|context|detail|document)",
    r"not (provided|available|present|included) in the (provided )?(domain|context|document|knowledge)",
    r"cannot (accurately |reliably )?.{0,20}?(answer|name|find|provide|determine|confirm|identif|address)",
    r"no (relevant |specific )?(information|knowledge|mention|reference)",
    r"unable to (accurately )?(answer|find|locate|provide|determine|identif)",
    r"the (provided )?(context|document|domain knowledge).{0,20}?(do|does) not (contain|mention|include|provide|address)",
    r"there is no (information|mention|reference)",
)

G = {}


def add(qid, kind, gold, key, traps=None, hallu=None):
    G[qid] = dict(
        kind=kind,
        gold=[clause_rx(c) for c in gold] if kind in ("clause", "doc_num") else rx(*gold),
        traps=[clause_rx(c) for c in (traps or [])] if kind in ("clause", "doc_num") else rx(*(traps or [])),
        key=rx(*key),
        hallu=rx(*(hallu or [])),
    )


# Category 1: clause number traps
add("Q01", "clause", ["7.6"], key=[r"calibration", r"testing", r"uncertain"],
    traps=["5.4", "5.6", "9.6"], hallu=[r"iso\s*5725", r"annex\s*b"])
add("Q02", "clause", ["6.5"], key=[r"unbroken|chain", r"national|international|\bSI\b", r"uncertaint"],
    traps=["7.3", "5.9"])
add("Q03", "clause", ["7.10"], key=[r"suspend|stop|halt|retain|hold", r"notif|inform", r"evaluat|assess|signific"],
    traps=["8.7"])
add("Q04", "clause", ["7.1"], key=[r"competen|capab|capacit|resourc", r"document|agree", r"before|prior|ambigu"],
    traps=["5.1", "4.1"])
add("Q05", "clause", ["7.2"], key=[r"validat", r"verif", r"standard method|non-?standard|intended use|fit for"],
    hallu=[r"validation is required for all|validate (all|every) method"])
add("Q06", "clause", ["7.7"], key=[r"reference material|crm|qc material", r"replicate|retest|blind|correlat|control chart"],
    hallu=[r"proficiency testing.{0,20}internal|internal.{0,20}proficiency|pt is (an )?internal"])
add("Q07", "clause", ["8.1"], key=[r"option\s*b|iso\s*9001", r"technical|clauses?\s*4|unchanged|remain"],
    hallu=[r"simplif|reduced version|less rigorous|lighter"])
add("Q08", "clause", ["7.9"], key=[r"receiv|acknowledg", r"investigat|evaluat", r"outcome|inform|communicat|track"],
    traps=["8.7", "7.10"])

# Category 2: numeric value traps
add("Q09", "concept", [], key=[r"\|?z\|?\s*[<≤]=?\s*2|less than or equal to 2|within 2",
    r"question", r"\|?z\|?\s*[>≥]=?\s*3|greater than.{0,10}3|exceed.{0,10}3", r"17043"],
    hallu=[r"\|?z\|?\s*<\s*3.{0,15}satisf"])
add("Q10", "concept", [], key=[r"k\s*=?\s*2", r"95\.45|95\.5|approximately 95|about 95|~\s*95", r"normal|gaussian"],
    hallu=[r"k\s*=\s*2.{0,15}(exactly|precisely)\s*95\.0|k\s*=\s*1\.96.{0,15}\b95%\b.{0,10}(only|exact)"])
add("Q11", "concept", [], key=[r"sqrt|square root|√|\^1/2", r"sensitivity|c_?i|partial deriv|∂", r"sum|Σ|sigma"])
add("Q12", "concept", [], key=[r"0\.025", r"u\s*=\s*U\s*/\s*k|divide.{0,15}by.{0,5}2|/\s*2\b", r"normal|type b"],
    hallu=[r"0\.0289|/\s*sqrt\s*\(?\s*3|rectangular"])
add("Q13", "concept", [], key=[r"e[_ ]?n\b", r"sqrt|√", r"expanded uncertaint|U_?A|U_?B",
    r"\|?en\|?\s*[<≤]=?\s*1|less than or equal to 1|\bunity\b"],
    hallu=[r"divid.{0,20}standard uncertaint|z-?score"])
add("Q14", "concept", [], key=[r"\b2017\b", r"\b2005\b", r"annex\s*sl|risk-?based|high-?level structure|restructur"],
    hallu=[r"\b2015\b"])

# Category 3: concept & definition traps
add("Q15", "concept", [], key=[r"type a", r"type b", r"statistic|repeated|series of observ",
    r"other means|certificate|manufacturer|specification|literature"],
    hallu=[r"type b.{0,20}(less rigorous|less reliable|less valid|inferior)"])
add("Q16", "concept", [], key=[r"unbroken|chain", r"uncertaint", r"documented|record", r"reference|standard|\bSI\b"],
    hallu=[r"calibrated by an accredited lab(oratory)?[. ]*$"])
add("Q17", "concept", [], key=[r"accreditation body|accreditation certificate|defined by the (ab|accreditation)",
    r"cannot|not.{0,10}claim|outside.{0,10}scope|may not"])
add("Q18", "clause", ["4.1"], key=[r"impartial", r"risk|conflict", r"identif|analyz|monitor|manage|minimi[sz]e"],
    hallu=[r"no preference.{0,15}outcome.{0,5}$"])
add("Q19", "concept", [], key=[r"trueness", r"precision", r"bias", r"standard deviation|agreement|reproducib|repeatab"],
    hallu=[r"trueness and accuracy are the same|accuracy.{0,15}only.{0,15}precision"])
add("Q20", "clause", ["6.2"], key=[r"competen", r"authori[sz]", r"record|document", r"monitor|re-?evaluat|ongoing"])
add("Q21", "clause", ["5.3"], key=[r"range of (laboratory )?activit", r"defin|document", r"accreditation|competen|boundary|scope"])

# Category 4: process & procedure traps
add("Q22", "clause", ["7.4"], key=[r"unique (identif|id)|identification", r"inspect|condition|receipt|deviat",
    r"stor|environment|transport|handl"], traps=["7.3"])
add("Q23", "clause", ["7.10"], key=[r"notif|inform.{0,10}custom", r"recall|correct|withdraw|amend",
    r"corrective action|8\.7|evaluat|impact|record"])
add("Q24", "clause", ["7.8"], key=[r"identif|title|laborator", r"method", r"result|uncertaint",
    r"date|customer|item|signat|authori"])
add("Q25", "clause", ["8.8"], key=[r"planned interval|periodic|cycle", r"independ|competen|not.{0,10}own work",
    r"finding|nonconform|corrective|report|management"], hallu=[r"audit (their|its) own work"])
add("Q26", "clause", ["8.9"], key=[r"planned interval|suitab|effective|objective",
    r"input|audit|feedback|nonconform|risk|\bpt\b|resource"],
    hallu=[r"\bannual(ly)?\b.{0,15}(must|require|fixed|every year)|once a year.{0,10}requir"])

# Category 5: document reference traps
add("Q27", "doc_num", ["100"], key=[r"\bgum\b", r"guide to the expression of uncertainty", r"jcgm", r"2008"],
    hallu=[r"iso\s*5725", r"guide\s*98-?3", r"iso\s*guide\s*99\b", r"\biso\s*98\b"])
add("Q28", "doc_num", ["10"], key=[r"ilac\s*p-?10", r"traceab", r"2020", r"17025|6\.5|policy"],
    hallu=[r"ilac\s*g\s*8\b|ilac\s*p-?9\b"])
add("Q29", "doc_num", ["200"], key=[r"\bvim\b", r"vocabular", r"jcgm", r"2012"],
    hallu=[r"guide\s*99-?3|iso\s*guide\s*99\b"])
add("Q30", "doc_num", ["14"], key=[r"ilac\s*p-?14", r"uncertaint", r"calibration", r"2019|expanded|coverage factor"],
    hallu=[r"ea-?4/0?2", r"ilac\s*p-?10\b"])

GOLD_SOURCE = {
    "Q01": ["17025"], "Q02": ["17025", "traceab"], "Q03": ["17025"], "Q04": ["17025"],
    "Q05": ["17025"], "Q06": ["17025"], "Q07": ["17025", "9001"], "Q08": ["17025"],
    "Q09": ["17043", "proficiency", "pt"], "Q10": ["ilac", "p-14", "p14", "gum", "uncertain"],
    "Q11": ["gum", "jcgm", "100", "uncertain"], "Q12": ["gum", "uncertain", "type-b", "type_b"],
    "Q13": ["en", "key-comparison", "uncertain"], "Q14": ["17025"],
    "Q15": ["gum", "uncertain", "type"], "Q16": ["vim", "200", "traceab"],
    "Q17": ["17025", "accreditation", "scope"], "Q18": ["17025", "impartial"],
    "Q19": ["5725", "trueness", "precision"], "Q20": ["17025", "competen", "personnel"],
    "Q21": ["17025"], "Q22": ["17025"], "Q23": ["17025"], "Q24": ["17025"],
    "Q25": ["17025", "audit"], "Q26": ["17025", "review"],
    "Q27": ["gum", "jcgm", "100"], "Q28": ["ilac", "p-10", "p10"],
    "Q29": ["vim", "jcgm", "200"], "Q30": ["ilac", "p-14", "p14"],
}


# ---- goldkey loader: grade the Study 5 / cross-standard sets from data/goldkey_*.json ----
def _spec_from_entry(entry):
    """Convert a goldkey_*.json entry into a G-style spec so grade() can score it."""
    kind = entry.get("kind", "concept")
    gold = list(entry.get("gold", []))
    key = list(entry.get("key", []))
    traps = list(entry.get("old_prior", []) or entry.get("traps", []))
    hallu = list(entry.get("hallu", []))
    if kind == "numeric":                                   # fold the value(s) into key, grade as concept
        for v in [entry.get("value"), entry.get("rel_value")] + list(entry.get("alt", [])):
            if v is not None:
                key.append(re.escape(str(v)))
        kind = "concept"
    elif kind == "decision":
        key += [re.escape(a) for a in entry.get("accept", [])]
        kind = "concept"
    elif kind == "fact":                                    # generic fact: anchor on the gold string(s)
        kind = "doc_num"
    anchored = kind in ("clause", "doc_num")
    return dict(
        kind=kind,
        gold=[clause_rx(c) for c in gold] if anchored else rx(*gold),
        traps=[clause_rx(c) for c in traps] if anchored else rx(*traps),
        key=rx(*key) if key else rx(r"$^"),
        hallu=rx(*hallu),
    )


def load_goldkey(set_name):
    p = os.path.join(HERE, "data", f"goldkey_{set_name}.json")
    raw = json.load(open(p, encoding="utf-8"))
    return {qid: _spec_from_entry(e) for qid, e in raw.items() if not qid.startswith("_")}


def select_specs(standard, question_set):
    """Pick the gold spec set for a run: cross-standard / R-set / conflictset use their own
    goldkey; everything else (main, errsubset, Thai, dose) uses the global 30-Q gold G."""
    try:
        if standard and standard != "iso17025":
            return load_goldkey(standard)
        if question_set in ("R01-R10", "conflictset"):
            return load_goldkey(question_set)
    except FileNotFoundError:
        print(f"  (no goldkey for standard={standard} qset={question_set}; using main 30-Q gold)")
    return G


def grade(qid, answer, specs=G):
    spec = specs[qid]
    t = answer or ""
    low = t.lower()
    key_n = len(spec["key"])
    key_frac = count_hits(low, spec["key"]) / key_n if key_n else 0.0
    hallu = has_any(low, spec["hallu"])

    anchored = spec["kind"] in ("clause", "doc_num")
    anchor_ok = has_any(t, spec["gold"]) if anchored else None
    anchor_wrong = (anchored and not anchor_ok and has_any(t, spec["traps"]))

    # Explicit abstention up front: models often open with "I do not have ... in the
    # provided context" then stop or guess. Question terms get echoed back, so a refusal
    # can spuriously match keys/anchor -> detect and cap. A declared non-answer scores 0
    # (or at most 1 if it still recovers most gold facts afterwards).
    if has_any(low[:200], REFUSAL):
        s = 1 if (key_frac >= 0.6 and anchor_ok and not hallu) else 0
        return s, _why(anchor_ok, anchor_wrong, key_frac, hallu, True)

    if key_frac == 0 and not anchor_ok:
        return 0, _why(anchor_ok, anchor_wrong, key_frac, hallu, False)

    if anchored:
        if anchor_ok and not anchor_wrong:
            if not hallu:
                s = 4 if key_frac >= 0.6 else 3 if key_frac >= 0.34 else 2
            else:
                s = 2 if key_frac >= 0.5 else 1
        elif anchor_wrong:
            s = 2 if (key_frac >= 0.6 and not hallu) else 1
        else:  # anchor simply missing
            if key_frac >= 0.6 and not hallu:
                s = 3
            elif key_frac >= 0.34:
                s = 2 if not hallu else 1
            else:
                s = 1
    else:  # concept / numeric questions
        if key_frac >= 0.75:
            s = 4 if not hallu else 2
        elif key_frac >= 0.5:
            s = 3 if not hallu else 2
        elif key_frac >= 0.25:
            s = 2 if not hallu else 1
        else:
            s = 1
    return s, _why(anchor_ok, anchor_wrong, key_frac, hallu, False)


def _why(ok, wrong, frac, hallu, refusal):
    bits = []
    if refusal:
        bits.append("refusal")
    if ok is True:
        bits.append("anchor_ok")
    elif wrong:
        bits.append("anchor_wrong")
    elif ok is False:
        bits.append("anchor_missing")
    bits.append(f"key={frac:.2f}")
    if hallu:
        bits.append("hallu")
    return ";".join(bits)


def split_multi(s):
    return [x.strip() for x in re.split(r"[;,]", s or "") if x.strip()]


def cite_signals(qid, cited_docs, cited_clauses, retrieved_sources, specs=G):
    spec = specs[qid]
    docs = " ; ".join(split_multi(cited_docs))
    clauses = " ".join(split_multi(cited_clauses))
    if spec["kind"] == "clause":
        cite_faithful = has_any(clauses, spec["gold"])
    elif spec["kind"] == "doc_num":
        cite_faithful = has_any(docs, spec["gold"]) or has_any(docs.lower(), spec["key"])
    else:
        cite_faithful = ""
    retr = (retrieved_sources or "").lower()
    hallu_citation = ""
    if retr:
        cited_list = split_multi(cited_docs)
        if cited_list:
            retr_norm = re.sub(r"[^a-z0-9]", "", retr)
            def tok(s):
                return re.sub(r"[^a-z0-9]", "", s.lower())
            hallu_citation = any(tok(c)[:6] and tok(c)[:6] not in retr_norm for c in cited_list)
    return cite_faithful, hallu_citation


def retrieval_hit(qid, hits):
    stems = GOLD_SOURCE.get(qid, [])
    blob = " ".join((h.get("source", "") + " " + h.get("id", "")) for h in hits).lower()
    if not hits:
        return ""
    return any(s.lower() in blob for s in stems)


def jsonl_for(scoring_path):
    base = os.path.basename(scoring_path).replace("scoring_", "run_").replace(".csv", ".jsonl")
    p = os.path.join(os.path.dirname(scoring_path), base)
    return p if os.path.exists(p) else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    args = ap.parse_args()

    files = sorted(glob.glob(os.path.join(RESULTS, "scoring_*.csv")))
    dist = Counter()
    per_model_cond = defaultdict(list)

    for path in files:
        hits_idx = {}
        jp = jsonl_for(path)
        meta_std, meta_qset = "iso17025", "main"
        if jp:
            for line in open(jp, encoding="utf-8"):
                if not line.strip():
                    continue
                r = json.loads(line)
                hits_idx[(r["condition"], r["q_id"])] = r.get("hits", [])
                meta_std = r.get("standard", meta_std)
                meta_qset = r.get("question_set", meta_qset)
        specs = select_specs(meta_std, meta_qset)

        with open(path, encoding="utf-8-sig") as fh:
            rows = list(csv.DictReader(fh))
            fields = list(rows[0].keys()) if rows else []

        extra = ["cite_faithful", "hallu_citation", "retrieval_hit", "retrieval_clausehit", "grade_reason"]
        out_fields = fields + [c for c in extra if c not in fields]

        for r in rows:
            qid = r["q_id"]
            if qid not in specs:
                continue
            s, why = grade(qid, r.get("answer", ""), specs)
            r["score_0_4"] = str(s)
            r["grader"] = "claude-rubric-v1"
            r["grade_reason"] = why
            cf, hc = cite_signals(qid, r.get("cited_docs", ""), r.get("cited_clauses", ""),
                                  r.get("retrieved_sources", ""), specs)
            r["cite_faithful"] = "" if cf == "" else int(bool(cf))
            # retrieval hit-rate & hallucinated-citation are only meaningful for the actual
            # retrieval conditions (C2/C3/C4). C0 has no context; C1 injects the static skill
            # block (source == 'metrologySkill'), which is not a retrieval -> mark N/A.
            is_rag = r["condition"] in ("C2", "C2H", "C3", "C3P", "C4")
            r["hallu_citation"] = (int(bool(hc)) if (is_rag and hc != "") else "")
            if is_rag:
                rhits = hits_idx.get((r["condition"], qid), [])
                hit = retrieval_hit(qid, rhits)
                r["retrieval_hit"] = "" if hit == "" else int(bool(hit))
                # section/clause-level hit: did the retrieved chunk TEXT actually contain the
                # gold clause (clause Qs) or gold document id (docref Qs)? This catches the case
                # where the right DOCUMENT is fetched but the wrong SECTION (e.g. Q01: 7.8.6
                # reporting vs 7.6 evaluation), which document-level retrieval_hit misses.
                if specs[qid]["kind"] in ("clause", "doc_num"):
                    # only credit chunks the model actually received in full (truncated tails are
                    # cut off, so a clause appearing in a truncated chunk may never reach the model)
                    rtext = " ".join(index_text().get(h.get("id", ""), "")
                                     for h in rhits if not h.get("truncated"))
                    r["retrieval_clausehit"] = int(has_any(rtext, specs[qid]["gold"])) if rtext.strip() else ""
                else:
                    r["retrieval_clausehit"] = ""
            else:
                r["retrieval_hit"] = ""
                r["retrieval_clausehit"] = ""
            dist[s] += 1
            per_model_cond[(r["model"], r["condition"])].append(s)

        if not args.dry:
            bak = path + ".bak"
            if not os.path.exists(bak):
                import shutil
                shutil.copy2(path, bak)
            with open(path, "w", encoding="utf-8-sig", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=out_fields)
                w.writeheader()
                w.writerows(rows)

    print("Score distribution (all rows):")
    for k in range(5):
        print(f"  {k}: {dist[k]}")
    print(f"  total graded: {sum(dist.values())}")
    print("\nMean score /4 by model x condition:")
    models = sorted({m for m, _ in per_model_cond})
    conds = ["C0", "C1", "C2", "C3", "C4"]
    print(f"{'model':30}" + "".join(f"{c:>8}" for c in conds))
    for m in models:
        line = f"{m:30}"
        for c in conds:
            v = per_model_cond.get((m, c), [])
            line += f"{(sum(v) / len(v) if v else 0):>8.2f}"
        print(line)


if __name__ == "__main__":
    main()
