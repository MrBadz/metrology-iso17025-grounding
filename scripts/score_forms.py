# -*- coding: utf-8 -*-
"""
score_forms.py — evaluate C0/C1/C2/C2H under TWO scoring rubrics and run paired stats.

Form 1 (standard): the 0-4 rubric already in score_0_4 (grade_answers / claude-rubric-v1).
Form 2 (penalty) : start from 4, then
    - WRONG reference (-2): an incorrect clause/document is asserted (wrong clause cited while
      the correct one is absent, or a hallucinated document identifier on a reference-bearing
      question). A *missing* reference is NOT penalised here — only a wrong one.
    - PARTIAL content (-1): only some of the key facts are present (0 < key coverage < 0.6).
    Score = max(0, 4 - 2*wrong_ref - 1*partial); refusal / no correct content = 0.
Both rubrics are deterministic and reuse the gold spec in grade_answers.py.

Output: results/analysis_C2H_twoforms.md
"""
import os, csv, glob, statistics
from collections import defaultdict
import grade_answers as ga
from analysis import wilcoxon, boot_ci, holm

MAIN = ["deepseek-r1-distill-qwen-7b", "gemma-4-e2b-it", "gemma-4-e2b-it-ud", "qwen2.5-7b"]
CONDS = ["C0", "C1", "C2", "C2H"]
CONTRASTS = [("C1", "C2"), ("C2H", "C2"), ("C2H", "C1")]
QIDS = [f"Q{n:02d}" for n in range(1, 31)]
HERE = os.path.dirname(os.path.abspath(__file__))


def penalty_score(r):
    """Form-2 penalty rubric. Uses the grader's citation signals so 'wrong reference' means
    ANY cited clause/document that is not the correct one (not just predefined traps)."""
    qid = r["q_id"]; spec = ga.G[qid]
    t = r.get("answer", ""); low = t.lower()
    kn = len(spec["key"])
    key_frac = ga.count_hits(low, spec["key"]) / kn if kn else 0.0
    anchored = spec["kind"] in ("clause", "doc_num")
    anchor_ok = ga.has_any(t, spec["gold"]) if anchored else None
    if ga.has_any(low[:200], ga.REFUSAL) or (key_frac == 0 and not anchor_ok):
        return 0
    # WRONG reference (-2): a clause/doc reference was cited AND it is not the correct one.
    # A *missing* reference is not penalised. Only defined for reference-bearing (clause/docref) Qs.
    wrong_ref = False
    if anchored:
        cited = (r.get("cited_clauses", "") if spec["kind"] == "clause"
                 else r.get("cited_docs", "")).strip()
        wrong_ref = bool(cited) and r.get("cite_faithful", "") == "0"
    partial = 0 < key_frac < 0.6                         # PARTIAL content (-1)
    return max(0, 4 - 2 * (1 if wrong_ref else 0) - 1 * (1 if partial else 0))


def load_rows():
    rows = []
    for f in glob.glob(os.path.join(HERE, "results", "scoring_*.csv")):
        b = os.path.basename(f)
        if "b1500" in b or "hraw" in b or "cot" in b:
            continue
        for r in csv.DictReader(open(f, encoding="utf-8-sig")):
            if r["model"] in MAIN and r["condition"] in CONDS:
                rows.append(r)
    return rows


def build(score_of):
    """score_of(row)->int. Returns mean-per-cell dict (model,cond,qid)->mean."""
    acc = defaultdict(list)
    for r in load_rows():
        acc[(r["model"], r["condition"], r["q_id"])].append(score_of(r))
    return {k: statistics.mean(v) for k, v in acc.items()}


def tables(cellmean, title, P):
    P(f"## {title}\n")
    P("| Model | " + " | ".join(CONDS) + " |")
    P("|" + "---|" * (len(CONDS) + 1))
    for m in MAIN:
        cells = []
        for c in CONDS:
            vals = [cellmean[(m, c, q)] for q in QIDS if (m, c, q) in cellmean]
            cells.append(f"{statistics.mean(vals):.2f} ({sum(vals):.0f}/120)" if vals else "-")
        P(f"| {m} | " + " | ".join(cells) + " |")
    P("")
    P("### Paired contrasts (Wilcoxon, rank-biserial r, 95% CI, Holm per model)\n")
    P("| Model | Contrast | mean diff | 95% CI | r | p (Holm) | sig |")
    P("|---|---|---|---|---|---|---|")
    for m in MAIN:
        raw, packs = [], []
        for a, b in CONTRASTS:
            qa = [q for q in QIDS if (m, a, q) in cellmean and (m, b, q) in cellmean]
            if not qa:
                continue
            diffs = [cellmean[(m, a, q)] - cellmean[(m, b, q)] for q in qa]
            W, z, p, r = wilcoxon(diffs)
            lo, hi = boot_ci(diffs)
            raw.append(p); packs.append((f"{a}-{b}", statistics.mean(diffs), lo, hi, r, p))
        for (lab, md, lo, hi, r, p), pa in zip(packs, holm(raw)):
            sig = "***" if pa < 0.001 else "**" if pa < 0.01 else "*" if pa < 0.05 else "ns"
            P(f"| {m} | {lab} | {md:+.3f} | [{lo:+.2f}, {hi:+.2f}] | {r:+.2f} | {pa:.4f} | {sig} |")
    P("")


def main():
    L = []
    P = L.append
    P("# C0 / C1 / C2 / C2H — two scoring rubrics\n")
    P("_C2 = raw RAG (blind 200-word chunks); C2H = raw RAG (heading-aware chunks). "
      "Same ~900-token grounding budget. 4 models x 4 repeats, deterministic grading._\n")
    f1 = build(lambda r: int(r["score_0_4"]))
    f2 = build(lambda r: penalty_score(r))
    tables(f1, "Form 1 — standard 0-4 rubric", P)
    tables(f2, "Form 2 — penalty rubric (wrong reference -2, partial content -1)", P)
    out = os.path.join(HERE, "results", "analysis_C2H_twoforms.md")
    open(out, "w", encoding="utf-8").write("\n".join(L))
    print("wrote", out)
    print("\n".join(L))


if __name__ == "__main__":
    main()
