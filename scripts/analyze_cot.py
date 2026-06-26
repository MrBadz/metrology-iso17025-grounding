# -*- coding: utf-8 -*-
"""
analyze_cot.py — analyse a reasoning-captured run to answer Reviewer 3, Comment 3
("did DeepSeek-R1's chain-of-thought conflict with how the grounding was read?").

Reads a run_*.jsonl produced with `--capture-reasoning` (records carry `reasoning` and
`finish_reason`) and, for each answer, decides whether the chain-of-thought reveals WHY the
final answer is wrong, relative to the gold clause/document:

  * truncated        : finish_reason == 'length' or the reasoning is left unclosed
                       -> the CoT exhausted the (tight 4096) budget before concluding.
  * considered_then_discarded : the gold clause/doc appears in the REASONING but the FINAL
                       answer does not cite it -> the model reasoned past the correct fact
                       (the clearest 'CoT overrides grounding' signal).
  * never_considered : gold absent from reasoning AND from the answer -> the reasoning never
                       surfaced the provided fact.
  * correct          : final answer cites the gold reference.

Usage:
    python analyze_cot.py results/run_<stamp>_deepseek-r1-distill-qwen-7b_cot.jsonl
    python analyze_cot.py "results/run_*deepseek*cot*.jsonl" --condition C1
Writes results/cot_analysis_<model>.md and prints a summary.
"""
import os, re, csv, glob, json, argparse, statistics
from collections import Counter, defaultdict
import grade_answers as ga

HERE = os.path.dirname(os.path.abspath(__file__))


def grounding_has_gold(qid, system):
    """Did the injected grounding actually contain the gold clause/doc anchor?"""
    spec = ga.G[qid]
    if spec["kind"] not in ("clause", "doc_num"):
        return None
    return ga.has_any(system or "", spec["gold"])


def text_has_gold(qid, text):
    spec = ga.G[qid]
    if spec["kind"] in ("clause", "doc_num"):
        return ga.has_any(text or "", spec["gold"])
    return ga.count_hits((text or "").lower(), spec["key"]) >= max(1, len(spec["key"]) // 2)


def classify(rec):
    qid = rec["q_id"]
    ans = rec.get("answer", "")
    reasoning = rec.get("reasoning", "") or ""
    finish = rec.get("finish_reason", "")
    spec = ga.G.get(qid)
    if spec is None:
        return "n/a", {}
    ans_ok = text_has_gold(qid, ans)
    if ans_ok:
        return "correct", {}
    truncated = finish == "length" or (reasoning and "<think>" in reasoning.lower()
                                       and "</think>" not in reasoning.lower())
    in_reasoning = text_has_gold(qid, reasoning) if reasoning else False
    if truncated:
        return "truncated", {"reasoning_tokens": rec.get("reasoning_tokens", 0)}
    if in_reasoning:
        return "considered_then_discarded", {}
    if reasoning:
        return "never_considered", {}
    return "no_reasoning_captured", {}


def excerpt_around_gold(qid, reasoning, width=160):
    spec = ga.G[qid]
    for pat in spec["gold"]:
        m = pat.search(reasoning or "")
        if m:
            i = m.start()
            return "…" + reasoning[max(0, i - width):i + width].replace("\n", " ").strip() + "…"
    return (reasoning or "")[:2 * width].replace("\n", " ")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pattern", help="run_*.jsonl (glob ok) produced with --capture-reasoning")
    ap.add_argument("--condition", default=None, help="restrict to one condition, e.g. C1")
    args = ap.parse_args()

    files = glob.glob(args.pattern)
    recs = [json.loads(l) for f in files for l in open(f, encoding="utf-8") if l.strip()]
    if args.condition:
        recs = [r for r in recs if r["condition"] == args.condition]
    if not recs:
        print(f"No records matched: {args.pattern}"); return

    have_reasoning = sum(1 for r in recs if (r.get("reasoning") or "").strip())
    model = recs[0].get("model", "model")
    print(f"records: {len(recs)} | with captured reasoning: {have_reasoning} "
          f"({100*have_reasoning/len(recs):.0f}%)")
    if have_reasoning == 0:
        print("\nNO reasoning was captured. LM Studio did not return reasoning_content and the\n"
              "content carried no <think> block. Enable the model's reasoning output in LM Studio\n"
              "(or use a build that returns reasoning_content) and re-run with --capture-reasoning.")
        return

    rtoks = [r.get("reasoning_tokens", 0) for r in recs if r.get("reasoning")]
    trunc = sum(1 for r in recs if r.get("finish_reason") == "length")
    cats = Counter(); rows = []
    for r in recs:
        cat, extra = classify(r)
        cats[cat] += 1
        rows.append((r, cat))

    L = []; P = L.append
    P(f"# Chain-of-thought analysis — {model}  (Reviewer 3, Comment 3)\n")
    P(f"_Run with `--capture-reasoning`. {len(recs)} answers"
      f"{(' (condition '+args.condition+')') if args.condition else ''}; "
      f"{have_reasoning} carried a captured reasoning trace._\n")
    P(f"- Reasoning length: median {int(statistics.median(rtoks))} tok, max {max(rtoks)} tok "
      f"(output budget shares the 4096 window with the ~900-token grounding).")
    P(f"- Truncated generations (finish_reason = length): {trunc}/{len(recs)} "
      f"({100*trunc/len(recs):.0f}%).\n")
    P("## CoT outcome breakdown\n")
    P("| Outcome | count |"); P("|---|---|")
    for k in ["correct", "truncated", "considered_then_discarded", "never_considered",
              "no_reasoning_captured"]:
        if cats.get(k):
            P(f"| {k} | {cats[k]} |")
    P("")
    P("**considered_then_discarded** is the direct evidence for R3.3: the gold clause/document "
      "appears inside the reasoning, yet the final answer abandons it.\n")

    P("## Cases where the reasoning saw the right answer but the final answer did not (override)\n")
    shown = 0
    for r, cat in rows:
        if cat == "considered_then_discarded" and shown < 12:
            P(f"### {r['condition']} {r['q_id']}  (gold: {gold_str(r['q_id'])})")
            P(f"- Final answer: {r.get('answer','')[:160].strip()}")
            P(f"- Reasoning excerpt near the gold reference: {excerpt_around_gold(r['q_id'], r.get('reasoning',''))}")
            P("")
            shown += 1
    if shown == 0:
        P("_None in this run._\n")

    P("## Truncated chains (budget exhausted before concluding)\n")
    shown = 0
    for r, cat in rows:
        if cat == "truncated" and shown < 8:
            P(f"- {r['condition']} {r['q_id']}: reasoning ~{r.get('reasoning_tokens',0)} tok, "
              f"finish={r.get('finish_reason','')}, final answer = {r.get('answer','')[:90].strip()!r}")
            shown += 1
    if shown == 0:
        P("_None._\n")

    # ---- stability across repeated runs (run_tag) ----
    tags = sorted({r.get("run_tag", "") for r in recs})
    realtags = [t for t in tags if t]
    if len(realtags) >= 2:
        SYM = {"correct": ".", "considered_then_discarded": "O", "never_considered": "n",
               "truncated": "t", "no_reasoning_captured": "?"}
        by_item = defaultdict(dict)
        for r in recs:
            by_item[(r["condition"], r["q_id"])][r.get("run_tag", "")] = classify(r)[0]
        nrep = len(realtags)
        ever_ovr = {k: d for k, d in by_item.items()
                    if any(v == "considered_then_discarded" for v in d.values())}
        ever_wrong = {k: d for k, d in by_item.items() if any(v != "correct" for v in d.values())}
        always_ovr = [k for k, d in ever_ovr.items()
                      if sum(v == "considered_then_discarded" for v in d.values()) == len(d)]
        maj_ovr = [k for k, d in ever_ovr.items()
                   if sum(v == "considered_then_discarded" for v in d.values()) >= (len(d) + 1) // 2]
        P("## Stability of the override pattern across %d repeats" % nrep)
        P("")
        P("- Distinct (condition, question) cells override at least once: **%d**." % len(ever_ovr))
        P("- Override in EVERY repeat (fully stable): **%d**; in a MAJORITY: **%d**."
          % (len(always_ovr), len(maj_ovr)))
        P("- Cells ever wrong (any error type): %d." % len(ever_wrong))
        P("")
        P("Per-cell outcome by repeat ( . correct, O override, n never-considered, t truncated ):")
        P("")
        P("| Cell | gold | " + " | ".join(realtags) + " | override/reps |")
        P("|" + "---|" * (len(realtags) + 3))
        for (cond, qid), d in sorted(ever_wrong.items(),
                                     key=lambda kv: -sum(v == "considered_then_discarded" for v in kv[1].values())):
            rowcells = " | ".join(SYM.get(d.get(t, ""), " ") for t in realtags)
            n_o = sum(v == "considered_then_discarded" for v in d.values())
            P("| %s %s | %s | %s | %d/%d |" % (cond, qid, gold_str(qid), rowcells, n_o, len(d)))
        P("")
        P("_An override recurring in a majority of repeats is a stable, reportable failure mode, "
          "not sampling noise._")
        P("")


    out = os.path.join(HERE, "results", f"cot_analysis_{re.sub(r'[^a-z0-9]+','-',model.lower())}.md")
    open(out, "w", encoding="utf-8").write("\n".join(L))
    print("\n".join(L[:40]))
    print("\nwrote", out)


GOLDS = {"Q01": "Clause 7.6", "Q02": "Clause 6.5", "Q03": "Clause 7.10", "Q04": "Clause 7.1",
         "Q05": "Clause 7.2", "Q06": "Clause 7.7.1", "Q07": "Clause 8.1", "Q08": "Clause 7.9",
         "Q27": "JCGM 100:2008", "Q28": "ILAC P-10:2020", "Q29": "JCGM 200:2012",
         "Q30": "ILAC P-14:07/2019", "Q14": "2017", "Q18": "Clause 4.1", "Q20": "Clause 6.2",
         "Q21": "Clause 5.3", "Q22": "Clause 7.4", "Q23": "Clause 7.10", "Q24": "Clause 7.8",
         "Q25": "Clause 8.8", "Q26": "Clause 8.9"}


def gold_str(qid):
    return GOLDS.get(qid, "(concept/numeric)")


if __name__ == "__main__":
    main()
