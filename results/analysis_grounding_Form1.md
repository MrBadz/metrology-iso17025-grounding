# Grounding-method comparison — Form-1 (standard 0–4 rubric)

Per-question protocol; 4 models × 4 repeated runs at temperature 0; deterministic 0–4 rubric grading.
All grounding constrained to the **same ~900-token budget** (token-budget parity). This is a distinct
follow-up to the single-prompt Condition A/B experiment in the main paper, so scores are reported as
mean rubric score /4 (total /120), not as the Condition-B percentages.

Conditions: **C0** no context · **C1** skill-file injection · **C2** local RAG, blind 200-word chunks ·
**C2H** local RAG, clause/heading-aware chunks.

## Accuracy (mean /4, total /120)

| Model | C0 baseline | C1 skill | C2 raw RAG (blind) | C2H raw RAG (heading) |
|---|---|---|---|---|
| DeepSeek-R1-Distill-Qwen-7B | 3.04 (91) | 3.57 (107) | 3.26 (98) | **3.63 (109)** |
| Gemma-4-E2B-it | 2.83 (85) | 3.76 (113) | 3.23 (97) | 3.28 (98) |
| Gemma-4-E2B-it-UD (IQ2) | 2.23 (67) | 3.71 (111) | 3.12 (94) | 3.23 (97) |
| Qwen2.5-7B | 3.07 (92) | 3.88 (116) | 3.62 (109) | 3.72 (112) |

## Paired contrasts (Wilcoxon, rank-biserial r, 95% bootstrap CI; family = {C1–C2, C2H–C2, C2H–C1})

- **C1 ≥ C2 (skill ≥ blind RAG)** in all four models: mean diff +0.26…+0.58 on /4. Significant for
  Gemma-4-E2B-it (r = 0.71, Holm p = 0.04). Curation matches or beats dynamic retrieval at equal budget.
- **C2H ≥ C2 (heading-aware ≥ blind chunking)** in all four models. Largest and most reliable for the
  reasoning model **DeepSeek-R1: +0.375 on /4, r = 0.74, 95% CI [+0.12, +0.67]** (Wilcoxon p = 0.010).
  For DeepSeek, heading-aware raw RAG (3.63) **matches the curated skill** (3.57).
- **C2H–C1**: heading-aware RAG is statistically indistinguishable from the skill for DeepSeek (+0.07, ns)
  and Qwen (−0.17, ns); the skill still leads for the two Gemma builds (−0.48).

## Mechanism (retrieval metric)

Heading-aware chunking raises the **clause/section-level retrieval hit-rate from 50% (C2) to 100% (C2H)**
while document-level hit barely moves (85% → 89%). Example (measurement-uncertainty question): blind
chunking retrieves the *7.8 reporting* passage (clause-level hit 0%; every model answers “7.8.6”),
whereas heading-aware chunking retrieves the *7.6 evaluation* clause and models answer correctly.

## Takeaway

Most raw-RAG failures on clause questions were a **chunking artifact** (the correct clause was split from
its heading), not a fundamental RAG limitation. With heading-aware chunking, local RAG approaches the
curated skill file for the reasoning model; the skill still leads for the smaller, more heavily quantized
Gemma models. Both grounding methods clearly beat the no-context baseline.
