# C0 / C1 / C2 / C2H — two scoring rubrics

_C2 = raw RAG (blind 200-word chunks); C2H = raw RAG (heading-aware chunks). Same ~900-token grounding budget. 4 models x 4 repeats, deterministic grading._

## Form 1 — standard 0-4 rubric

| Model | C0 | C1 | C2 | C2H |
|---|---|---|---|---|
| deepseek-r1-distill-qwen-7b | 3.04 (91/120) | 3.57 (107/120) | 3.26 (98/120) | 3.63 (109/120) |
| gemma-4-e2b-it | 2.83 (85/120) | 3.76 (113/120) | 3.23 (97/120) | 3.28 (98/120) |
| gemma-4-e2b-it-ud | 2.23 (67/120) | 3.71 (111/120) | 3.12 (94/120) | 3.23 (97/120) |
| qwen2.5-7b | 3.07 (92/120) | 3.88 (116/120) | 3.62 (109/120) | 3.72 (112/120) |

### Paired contrasts (Wilcoxon, rank-biserial r, 95% CI, Holm per model)

| Model | Contrast | mean diff | 95% CI | r | p (Holm) | sig |
|---|---|---|---|---|---|---|
| deepseek-r1-distill-qwen-7b | C1-C2 | +0.308 | [-0.12, +0.76] | +0.29 | 0.5254 | ns |
| deepseek-r1-distill-qwen-7b | C2H-C2 | +0.375 | [+0.12, +0.66] | +0.74 | 0.0292 | * |
| deepseek-r1-distill-qwen-7b | C2H-C1 | +0.067 | [-0.27, +0.38] | +0.19 | 0.5254 | ns |
| gemma-4-e2b-it | C1-C2 | +0.525 | [+0.14, +0.95] | +0.71 | 0.0421 | * |
| gemma-4-e2b-it | C2H-C2 | +0.050 | [-0.34, +0.40] | +0.23 | 0.5049 | ns |
| gemma-4-e2b-it | C2H-C1 | -0.475 | [-0.91, -0.08] | -0.63 | 0.0560 | ns |
| gemma-4-e2b-it-ud | C1-C2 | +0.583 | [+0.15, +1.08] | +0.58 | 0.0849 | ns |
| gemma-4-e2b-it-ud | C2H-C2 | +0.108 | [-0.26, +0.52] | +0.12 | 0.7120 | ns |
| gemma-4-e2b-it-ud | C2H-C1 | -0.475 | [-0.90, -0.07] | -0.51 | 0.0849 | ns |
| qwen2.5-7b | C1-C2 | +0.258 | [-0.03, +0.62] | +0.52 | 0.4271 | ns |
| qwen2.5-7b | C2H-C2 | +0.092 | [-0.04, +0.24] | +0.57 | 0.4977 | ns |
| qwen2.5-7b | C2H-C1 | -0.167 | [-0.51, +0.08] | -0.42 | 0.4977 | ns |

## Form 2 — penalty rubric (wrong reference -2, partial content -1)

| Model | C0 | C1 | C2 | C2H |
|---|---|---|---|---|
| deepseek-r1-distill-qwen-7b | 3.07 (92/120) | 3.62 (109/120) | 3.45 (104/120) | 3.75 (112/120) |
| gemma-4-e2b-it | 3.13 (94/120) | 3.85 (116/120) | 3.54 (106/120) | 3.56 (107/120) |
| gemma-4-e2b-it-ud | 2.43 (73/120) | 3.75 (112/120) | 3.33 (100/120) | 3.48 (104/120) |
| qwen2.5-7b | 3.17 (95/120) | 3.92 (118/120) | 3.69 (111/120) | 3.82 (114/120) |

### Paired contrasts (Wilcoxon, rank-biserial r, 95% CI, Holm per model)

| Model | Contrast | mean diff | 95% CI | r | p (Holm) | sig |
|---|---|---|---|---|---|---|
| deepseek-r1-distill-qwen-7b | C1-C2 | +0.175 | [-0.23, +0.59] | +0.21 | 0.8419 | ns |
| deepseek-r1-distill-qwen-7b | C2H-C2 | +0.300 | [+0.03, +0.62] | +0.62 | 0.2261 | ns |
| deepseek-r1-distill-qwen-7b | C2H-C1 | +0.125 | [-0.18, +0.42] | +0.23 | 0.8419 | ns |
| gemma-4-e2b-it | C1-C2 | +0.308 | [+0.00, +0.70] | +0.64 | 0.2402 | ns |
| gemma-4-e2b-it | C2H-C2 | +0.017 | [-0.35, +0.33] | +0.18 | 0.7353 | ns |
| gemma-4-e2b-it | C2H-C1 | -0.292 | [-0.67, -0.01] | -0.72 | 0.2402 | ns |
| gemma-4-e2b-it-ud | C1-C2 | +0.417 | [+0.00, +0.89] | +0.50 | 0.3283 | ns |
| gemma-4-e2b-it-ud | C2H-C2 | +0.142 | [-0.20, +0.54] | +0.15 | 0.6496 | ns |
| gemma-4-e2b-it-ud | C2H-C1 | -0.275 | [-0.68, +0.07] | -0.37 | 0.3700 | ns |
| qwen2.5-7b | C1-C2 | +0.233 | [-0.05, +0.59] | +0.40 | 0.9418 | ns |
| qwen2.5-7b | C2H-C2 | +0.125 | [-0.05, +0.34] | +0.48 | 0.9418 | ns |
| qwen2.5-7b | C2H-C1 | -0.108 | [-0.44, +0.11] | -0.14 | 0.9418 | ns |
