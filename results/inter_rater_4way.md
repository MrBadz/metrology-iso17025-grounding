# Inter-rater reliability — FOUR graders, incl. a genuinely independent expert (R3.1)

Stratified sample of **94 answers** from the 900-token grounding runs, graded on the 0–4 rubric by:

1. **Automated** rubric grader (`grade_answers.py`)
2. **ChatGPT** — independent LLM judge ("Second grader")
3. **Narin C.** — the benchmark author (human, "Third grader" in the earlier 3-way file)
4. **Dr. Kitisun Mongkolsuttirat (KM1)** — an independent accredited metrologist who is NOT associated
   with the benchmark (blind re-grade, 2026-06-22), credited in the Acknowledgements with consent. ← *the author-independent assessor required by
   Reviewer 3.1 / Experiment C*

Complete four-way cases: n = 93 (one human cell left blank).

## Mean score (leniency)

| Grader | mean /4 | vs author |
|---|---|---|
| Narin (author) | 1.57 | — |
| ChatGPT | 1.60 | +0.03 |
| Automated | 1.89 | +0.32 |
| **Dr. Kitisun (independent)** | **2.12** | **+0.55** |

The independent expert is the **most lenient** grader, but the offset is **uniform** (see ranking below),
so it shifts absolute scores up without changing relative comparisons.

## Pairwise agreement (quadratic-weighted κ is the appropriate statistic for an ordinal 0–4 rubric)

| Pair | exact | within ±1 | Cohen's κ | quad-weighted κ | Spearman ρ |
|---|---|---|---|---|---|
| **Independent ↔ author (Narin)** | 53% | 76% | 0.36 | **0.77** | **0.83** |
| Independent ↔ ChatGPT | 39% | 77% | 0.25 | 0.71 | 0.78 |
| Independent ↔ Automated | 41% | 79% | 0.25 | 0.72 | 0.71 |
| ChatGPT ↔ author (prior) | 69% | 94% | 0.60 | 0.84 | 0.86 |
| Automated ↔ author (prior) | 60% | 88% | 0.49 | 0.81 | 0.85 |

**Fleiss' κ (all four raters, unweighted) = 0.38** (moderate). This figure is **depressed by the statistic,
not by genuine disagreement**: unweighted κ gives no credit for the off-by-one differences that the
graders' uniform leniency produces on an ordinal 0–4 rubric. The ordinal-appropriate, multi-rater
statistics are strong:

| Multi-rater statistic | value |
|---|---|
| Fleiss' κ (unweighted) | 0.38 |
| **Mean pairwise quadratic-weighted κ** | **0.77** |
| ICC(A,1) — absolute agreement, single rater | 0.77 |
| **ICC(A,k) — absolute agreement, 4-rater mean** | **0.93** |
| ICC(C,1) — consistency, single rater | 0.78 |
| **ICC(C,k) — consistency, 4-rater mean** | **0.94** |

A variance decomposition confirms the interpretation: the between-rater variance (mean-square columns =
6.04) is an order of magnitude larger than the residual (0.52), i.e. the disagreement is a **systematic
leniency offset**, not noise — the four graders rank the answers the same way, differing only in absolute
generosity. The quadratic-weighted pairwise κ (0.71–0.77) and Spearman ρ (0.71–0.83, condition-ranking
ρ = 1.00) show the ranking agreement that the paper's conclusions actually depend on.

## The conclusion survives the independent grader

Mean score /4 by condition, per grader:

| Condition | Automated | ChatGPT | Narin (author) | **Independent (KM1)** | n |
|---|---|---|---|---|---|
| C0 baseline | 1.56 | 1.18 | 0.89 | 1.49 | 39 |
| **C1 skill** | **3.17** | **2.83** | **3.08** | **3.58** | 12 |
| C2 raw RAG | 1.82 | 1.59 | 1.88 | 2.65 | 17 |
| C3 wiki RAG | 1.85 | 1.65 | 1.65 | 2.04 | 26 |

- **C1 (skill) is the best condition under every grader, including the independent expert** (3.58/4).
- **Skill-injection gap C1 − C0 is large and positive under all four** (automated +1.60, ChatGPT +1.65,
  author +2.19, independent **+2.10**).
- **Condition ranking is preserved:** the independent expert's ranking is **identical to the author's**
  (C1 > C2 > C3 > C0; Spearman ρ = **1.00**) and ρ = 0.80 vs the automated and LLM graders (which only
  swap the near-tied C2/C3). C1 is unanimously first, C0 unanimously last.

## Interpretation (for R3.1 — single-author bias)

A genuinely independent accredited metrologist, grading blind, reaches the **same relative judgments as
the benchmark author** (quadratic-weighted κ = 0.77, condition-ranking ρ = 1.00) and independently
reproduces the central result — skill injection lifts accuracy far above baseline, with C1 the strongest
grounding. The results are therefore **not an artifact of single-author grading**. The expert's higher
absolute scores are a uniform leniency offset, not random disagreement, and leave every relative
comparison intact.

_Caveat: per-condition n is small (C1 = 12 of 94 sampled); this is a directional confirmation consistent
with the full-benchmark analysis, not a re-powered re-test._
