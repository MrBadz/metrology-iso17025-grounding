# Grounding Small Local LLMs for ISO/IEC 17025 Metrology Consulting

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.20916963.svg)](https://doi.org/10.5281/zenodo.20916963)

A reproducible benchmark and a reusable domain-knowledge "skill" for reducing
hallucination when small, locally-deployed language models answer **ISO/IEC
17025:2017** laboratory-accreditation and metrology questions.

This repository accompanies the IMSA 2026 study *"Can a ~900-token domain skill
file ground small local LLMs on ISO/IEC 17025?"* It contains the skill file, the
30-question benchmark, the prompts, the model outputs, the evaluation/RAG
pipeline, and the scored results.

---

## TL;DR findings

- Injecting a compact (~900-token) ISO/IEC 17025 knowledge block as context
  raised mean accuracy from **30.0% → 83.1%** across four small local models
  (Wilcoxon signed-rank *p* < 0.001; rank-biserial *r* = 0.87–1.00).
- **Quantization quality beats parameter count.** A 2B model at 4-bit (Gemma-4-E2B
  IQ4_NL) outscored both 7B models.
- A curated skill block (**C1**) beats raw chunked RAG (**C2**) and even
  curated-wiki RAG (**C3**) at the *same* token budget; heading-aware RAG (**C2H**)
  closes much of the gap.
- Document-reference identifiers (GUM, VIM, ILAC P-10, ILAC P-14) are the
  hardest category and the most-fabricated content domain-wide.

See [`results/analysis_summary.md`](results/analysis_summary.md) and
[`results/STUDY1_RESULTS.md`](results/STUDY1_RESULTS.md) for full tables.

---

## Repository layout

```
skill/                  The domain-knowledge skill files
  metrologySkill.md           Production consultant skill (full, human-facing)
  metrologySkill_benchmark.md FROZEN ~1k-token grounding block used in the study

benchmark/
  questions/            30-question benchmark + verified answer key + scoring sheet
  prompts/              Condition A (no skill) / B (with skill) / batch template
  model-answers/        Raw model outputs (per model, per condition)

scripts/                Evaluation + RAG pipeline (Python)
  README.md             How to run the benchmark end-to-end

results/                Scored CSVs, per-run manifests, and written analyses
docs/                   Disclaimers and notes
```

## Two skill files — read this first

| File | Role | Edit? |
|---|---|---|
| `skill/metrologySkill.md` | **Production** consultant skill (~4.2k tokens). Kept current and correct, for real use. | Yes — improve freely. |
| `skill/metrologySkill_benchmark.md` | **Frozen** ~1k-token grounding block. Defines the token-budget parity ceiling for the study's C1/C2/C2H/C3 conditions. | **No** — editing invalidates collected results. Branch a new variant + re-run all conditions instead. |

## The benchmark

30 questions across 5 trap categories that probe the failure modes where LLMs
hallucinate confidently on 17025: clause numbers (8), numeric values (6),
concepts/definitions (7), procedures (5), and document references (4). Each
answer is graded on a 0–4 rubric (max 120); `pass = score ≥ 3`.

- Questions: [`benchmark/questions/iso17025_questions.md`](benchmark/questions/iso17025_questions.md)
- Verified answer key: [`benchmark/questions/iso17025_answers.md`](benchmark/questions/iso17025_answers.md)

## Reproducing the study

Full instructions are in [`scripts/README.md`](scripts/README.md). In short: run
two models in LM Studio (a chat model at `n_ctx = 4096` and `bge-m3` for
embeddings), build the retrieval index once, then run the grounding benchmark
across conditions C0 (baseline), C1 (skill), C2/C2H (raw RAG), C3 (wiki RAG),
and optionally C4 (wiki + skill). Grounding is capped to a common ~900-token
budget so every condition is compared fairly.

```bash
pip install requests numpy pypdf python-docx
python build_index.py            # one-time
python run_grounding_benchmark.py
```

Conditions **C0** (baseline) and **C1** (skill) run from the files shipped here.
The RAG conditions (**C2/C2H/C3**) additionally need a **source vault** of
standards documents, which is *not* shipped (copyright) — supply your own via the
`VAULT_DIR` env var. See [`scripts/README.md`](scripts/README.md) → *Source documents*.

Derived artifacts (retrieval indexes, raw per-run JSONL) are **not** committed —
they regenerate from the scripts. Scored CSVs and run manifests are included for
audit.

To publish this repo (GitHub + a citable Zenodo DOI), follow
[`RELEASE_STEPS.md`](RELEASE_STEPS.md).


## Acknowledgments

We thank **Dr. Kitisun Mongkolsuttirat** (Group Leader of the Primary Length Standard Group and Assistant Quality Manager, NIMT) for providing an independent accredited metrologist's
grading of a stratified sample of model answers (used in `results/inter_rater_4way.md`), and the
National Institute of Metrology (NIMT), Thailand, for domain expertise and technical review support.

## License

This repository is dual-licensed:

- **Code** (everything in `scripts/`, and any `*.py`): [MIT](LICENSE).
- **Documentation, data, prompts, the skill files, and results** (`skill/`,
  `benchmark/`, `results/`, `docs/`, `*.md`): [CC BY 4.0](LICENSE-docs).

See [`docs/DISCLAIMER.md`](docs/DISCLAIMER.md) regarding ISO/IEC standard
copyright — this repo contains original summaries and clause maps, **not** the
text of the standards themselves.

## How to cite

If you use this benchmark or skill, please cite it (see [`CITATION.cff`](CITATION.cff)):

> Narin Chanthawong. (2026). *Grounding Small Local LLMs for ISO/IEC 17025
> Metrology Consulting* (Version 1.0.0) [Data set and software]. National
> Institute of Metrology (Thailand). https://doi.org/10.5281/zenodo.20916963

_(The DOI is assigned automatically when you publish the G