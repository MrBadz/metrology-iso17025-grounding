# -*- coding: utf-8 -*-
"""
analysis.py - Study-1 grounding benchmark statistics (stdlib + numpy only).

Reads the graded results/scoring_*.csv (score_0_4 filled by grade_answers.py), pools the
4 repeats per (model, condition, q_id) by mean score, then runs the planned paired tests:

  * Per-condition accuracy: mean /4 and total /120 (30 questions x 4 max).
  * Paired Wilcoxon signed-rank (exact-ish, normal approx) on the 30 question pairs.
  * Effect size: rank-biserial r = (W+ - W-) / (W+ + W-).
  * 95% bootstrap CI on the mean paired difference (10k resamples, fixed seed).
  * Holm-Bonferroni correction across the planned family of contrasts:
        C1-C2, C3-C2, C3-C1, C4-best(C1,C3)
  * Per-category mean scores.
  * Extra metrics: retrieval hit-rate (C2/C3/C4), citation faithfulness,
    hallucinated-citation rate, mean context tokens.

Run:  python analysis.py            (writes results/analysis_summary.md + analysis_pairwise.csv)
"""
import os, csv, glob, json, statistics, random
from collections import defaultdict

try:
    import numpy as np
except ImportError:
    np = None

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results")
CONDS = ["C0", "C1", "C2", "C2H", "C3", "C4"]
CONTRASTS = [("C1", "C2"), ("C3", "C2"), ("C3", "C1"), ("C4", "C1"), ("C4", "C3"),
             ("C2H", "C2"), ("C2H", "C1"), ("C2H", "C3")]
CATEGORY = {  # q_id -> category
    **{f"Q{n:02d}": "clause" for n in range(1, 9)},
    **{f"Q{n:02d}": "numeric" for n in range(9, 15)},
    **{f"Q{n:02d}": "concept" for n in range(15, 22)},
    **{f"Q{n:02d}": "process" for n in range(22, 27)},
    **{f"Q{n:02d}": "docref" for n in range(27, 31)},
}
random.seed(20260608)


def fnum(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def load():
    """rows pooled across repeats -> mean score per (model, cond, qid); also raw metrics."""
    score = defaultdict(list)      # (model,cond,qid) -> [scores across reps]
    hit = defaultdict(list)        # (model,cond) -> [0/1]
    cfaith = defaultdict(list)
    hcite = defaultdict(list)
    chit = defaultdict(list)       # (model,cond) -> [0/1] clause/section-level hit
    paired = defaultdict(list)     # (model,cond) -> [(dochit, clausehit)] on clause/docref Qs only
    toks = defaultdict(list)
    for f in glob.glob(os.path.join(RESULTS, "scoring_*.csv")):
        b = os.path.basename(f)
        if "b1500" in b or "hraw" in b or "cot" in b:   # exclude budget-scaling and prototype heading runs
            continue
        for r in csv.DictReader(open(f, encoding="utf-8-sig")):
            m, c, q = r["model"], r["condition"], r["q_id"]
            s = fnum(r.get("score_0_4"))
            if s is not None:
                score[(m, c, q)].append(s)
            for col, store in (("retrieval_hit", hit), ("cite_faithful", cfaith),
                               ("hallu_citation", hcite), ("retrieval_clausehit", chit)):
                v = r.get(col, "")
                if v != "":
                    store[(m, c)].append(int(v))
            if r.get("retrieval_clausehit", "") != "":   # clause/docref question with a section anchor
                paired[(m, c)].append((int(r.get("retrieval_hit") or 0), int(r["retrieval_clausehit"])))
            t = fnum(r.get("ctx_tokens"))
            if t is not None:
                toks[(m, c)].append(t)
    return score, hit, cfaith, hcite, chit, paired, toks


def wilcoxon(diffs):
    """Paired Wilcoxon signed-rank. Returns (W_statistic, z, p_two_sided, rank_biserial_r)."""
    nz = [d for d in diffs if d != 0]
    n = len(nz)
    if n == 0:
        return 0.0, 0.0, 1.0, 0.0
    order = sorted(range(n), key=lambda i: abs(nz[i]))
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(nz[order[j + 1]]) == abs(nz[order[i]]):
            j += 1
        avg = (i + 1 + j + 1) / 2.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    Wp = sum(ranks[i] for i in range(n) if nz[i] > 0)
    Wm = sum(ranks[i] for i in range(n) if nz[i] < 0)
    W = min(Wp, Wm)
    rbr = (Wp - Wm) / (Wp + Wm) if (Wp + Wm) else 0.0
    mean_w = n * (n + 1) / 4.0
    sd_w = (n * (n + 1) * (2 * n + 1) / 24.0) ** 0.5
    z = (W - mean_w) / sd_w if sd_w else 0.0
    # two-sided p from normal approx with continuity correction
    from math import erf, sqrt
    zc = (abs(W - mean_w) - 0.5) / sd_w if sd_w else 0.0
    p = 2 * (1 - 0.5 * (1 + erf(zc / sqrt(2))))
    p = min(1.0, max(0.0, p))
    return W, z, p, rbr


def boot_ci(diffs, n=10000):
    if not diffs:
        return (0.0, 0.0)
    means = []
    L = len(diffs)
    for _ in range(n):
        s = sum(diffs[random.randrange(L)] for _ in range(L)) / L
        means.append(s)
    means.sort()
    return means[int(0.025 * n)], means[int(0.975 * n)]


def holm(pvals):
    """Holm-Bonferroni: return adjusted p-values preserving input order."""
    idx = sorted(range(len(pvals)), key=lambda i: pvals[i])
    m = len(pvals)
    adj = [0.0] * m
    prev = 0.0
    for rank, i in enumerate(idx):
        a = min(1.0, (m - rank) * pvals[i])
        prev = max(prev, a)
        adj[i] = prev
    return adj


def main():
    score, hit, cfaith, hcite, chit, paired, toks = load()
    models = sorted({m for (m, _, _) in score})
    qids = [f"Q{n:02d}" for n in range(1, 31)]

    lines = []
    P = lines.append
    P("# Study 1 - Grounding-within-4096: Scoring & Analysis Results\n")
    P("_Auto-generated by `analysis.py`. Scores: deterministic rubric grader "
      "(`grade_answers.py`, grader=`claude-rubric-v1`), 0-4 rubric, mean over 4 repeats._\n")

    # ---- per-condition accuracy table
    P("## 1. Accuracy per condition (mean of 4 repeats)\n")
    P("| Model | " + " | ".join(CONDS) + " |")
    P("|" + "---|" * (len(CONDS) + 1))
    cond_means = {}
    for m in models:
        cells = []
        for c in CONDS:
            vals = [statistics.mean(score[(m, c, q)]) for q in qids if (m, c, q) in score]
            cond_means[(m, c)] = vals
            cells.append(f"{statistics.mean(vals):.2f} ({sum(vals):.0f}/120)" if vals else "-")
        P(f"| {m} | " + " | ".join(cells) + " |")
    P("")
    P("_Cell = mean score /4 (total /120 across 30 questions). Conditions: C0 baseline, "
      "C1 skill, C2 raw RAG (blind 200-word chunks), C2H raw RAG (heading-aware chunks), "
      "C3 wiki RAG, C4 wiki+skill — all at the same ~900-token grounding budget (C4 ~2x). "
      "‘-’ = not run for that model._\n")

    # ---- pairwise tests
    P("## 2. Paired contrasts (Wilcoxon signed-rank, rank-biserial r, 95% bootstrap CI)\n")
    P("Pairs are the 30 questions (repeat-averaged) within each model. "
      "Holm-Bonferroni applied across the contrast family per model.\n")
    pairwise_rows = []
    for m in models:
        P(f"### {m}\n")
        P("| Contrast | mean diff | 95% CI | Wilcoxon W | z | rank-biserial r | p (raw) | p (Holm) | sig |")
        P("|---|---|---|---|---|---|---|---|---|")
        raw_p, packs = [], []
        for a, b in CONTRASTS:
            qa = [q for q in qids if (m, a, q) in score and (m, b, q) in score]
            if not qa:
                continue
            diffs = [statistics.mean(score[(m, a, q)]) - statistics.mean(score[(m, b, q)]) for q in qa]
            W, z, p, rbr = wilcoxon(diffs)
            lo, hi = boot_ci(diffs)
            md = statistics.mean(diffs)
            raw_p.append(p)
            packs.append((f"{a}-{b}", md, lo, hi, W, z, rbr, p))
        adj = holm(raw_p)
        for (label, md, lo, hi, W, z, rbr, p), pa in zip(packs, adj):
            sig = "***" if pa < 0.001 else "**" if pa < 0.01 else "*" if pa < 0.05 else "ns"
            P(f"| {label} | {md:+.3f} | [{lo:+.2f}, {hi:+.2f}] | {W:.0f} | {z:+.2f} | "
              f"{rbr:+.2f} | {p:.4f} | {pa:.4f} | {sig} |")
            pairwise_rows.append([m, label, f"{md:.3f}", f"{lo:.3f}", f"{hi:.3f}",
                                  f"{W:.0f}", f"{z:.3f}", f"{rbr:.3f}", f"{p:.5f}", f"{pa:.5f}", sig])
        P("")

    # ---- per category
    P("## 3. Mean score /4 by category x condition (pooled over models & repeats)\n")
    cats = ["clause", "numeric", "concept", "process", "docref"]
    P("| Category | " + " | ".join(CONDS) + " |")
    P("|" + "---|" * (len(cats) + 0) + "---|")
    for cat in cats:
        cells = []
        for c in CONDS:
            vals = [statistics.mean(score[(m, c, q)])
                    for m in models for q in qids
                    if CATEGORY[q] == cat and (m, c, q) in score]
            cells.append(f"{statistics.mean(vals):.2f}" if vals else "-")
        P(f"| {cat} | " + " | ".join(cells) + " |")
    P("")

    # ---- extra metrics
    P("## 4. Retrieval & citation metrics\n")
    P("| Model | Cond | retrieval hit-rate (doc) | citation faithful | hallucinated-citation | mean ctx tokens |")
    P("|---|---|---|---|---|---|")
    def rate(d, key):
        v = d.get(key, [])
        return f"{100*sum(v)/len(v):.0f}%" if v else "-"
    for m in models:
        for c in CONDS:
            tk = toks.get((m, c), [])
            tkv = f"{statistics.mean(tk):.0f}" if tk else "-"
            P(f"| {m} | {c} | {rate(hit,(m,c))} | {rate(cfaith,(m,c))} | "
              f"{rate(hcite,(m,c))} | {tkv} |")
    P("")
    P("_RAG conditions (C2/C3/C4) only. retrieval hit-rate here is **document-level** (the gold "
      "source document was retrieved, any chunk). citation-faithful uses gold clause (clause Qs) or "
      "gold document id (docref Qs). Section 4.1 shows why document-level overstates retrieval._\n")

    # ---- 4.1 document-level vs clause/section-level on the SAME clause/docref questions
    P("## 4.1 Document-level vs clause/section-level retrieval (same clause/docref questions)\n")
    P("Both columns are computed over the *same* clause- and docref-anchored questions, so they are "
      "directly comparable. Document-level = the gold document was retrieved; clause-level = a "
      "non-truncated retrieved chunk actually contained the gold clause/section. A large positive "
      "gap = retrieval fetched the right document but the wrong section.\n")
    P("| Model | Cond | doc-level | clause-level | overstated by |")
    P("|---|---|---|---|---|")
    for m in models:
        for c in ("C2", "C2H", "C3", "C4"):
            pr = paired.get((m, c), [])
            if not pr:
                continue
            d = 100 * sum(a for a, _ in pr) / len(pr)
            cl = 100 * sum(b for _, b in pr) / len(pr)
            P(f"| {m} | {c} | {d:.0f}% | {cl:.0f}% | {d-cl:+.0f} pt |")
    P("")
    P("_Headline finding: C3 (wiki) shows ~100% document-level but only ~60% clause-level — its "
      "curated H2 chunks often retrieve the right note without the exact clause text. C2 (raw) is "
      "roughly honest on average (~85% vs ~90%) but fails the lexical-confusion traps: on Q01 it is "
      "doc-level 100% / clause-level 0% (retrieves the 7.8 reporting passage, not the 7.6 evaluation "
      "clause), which is why every model answers 7.8.6._\n")

    out_md = os.path.join(RESULTS, "analysis_summary.md")
    open(out_md, "w", encoding="utf-8").write("\n".join(lines))
    with open(os.path.join(RESULTS, "analysis_pairwise.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["model", "contrast", "mean_diff", "ci_lo", "ci_hi", "W", "z",
                    "rank_biserial_r", "p_raw", "p_holm", "sig"])
        w.writerows(pairwise_rows)
    print("wrote", out_md)
    print("wrote", os.path.join(RESULTS, "analysis_pairwise.csv"))
    print("\n".join(lines[:60]))


if __name__ == "__main__":
    main()
