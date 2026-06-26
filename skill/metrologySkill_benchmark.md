---
name: metrology-iso17025-benchmark
variant: benchmark
description: >
  FROZEN benchmark grounding for Study 1 Condition B (C1). This is the exact ~1,031–1,143
  token DOMAIN KNOWLEDGE block injected before every C1 run. It defines the token-budget
  PARITY ceiling that C2 (raw RAG), C2H (heading-aware RAG) and C3 (wiki RAG) are matched to.
  DO NOT EDIT without re-running the full grounding benchmark — any change invalidates the
  already-collected C1/C2/C2H/C3 results and breaks budget parity.
---

# Benchmark Skill (Condition B / C1) — FROZEN

> **Role.** This file is the *experimental* grounding, not the production consultant skill.
> Its only job is to be the fixed, parity-defining knowledge block for the paper's grounding
> conditions. The richer, human-facing version is `metrologySkill.md` (production).
>
> **Live source of truth.** The benchmark pipeline does **not** read this file. It extracts the
> `[DOMAIN KNOWLEDGE]` block from `claude question/prompt_B_with_skill.md`
> (`rag_common.load_skill_block()`), and `rag_common.approx_tokens()` of that block sets the RAG
> budget for C2/C2H/C3. This file is a faithful, version-controlled *copy of record* of that block.
>
> **Size (as run).** Knowledge block ≈ **1,031 tokens** (≈ 1,143 with the prompt scaffold the
> regex captures). The paper refers to this as the "~900-token skill block."
>
> **Do not modify.** Editing this content — even to fix a designation — would change the C1
> answers and the parity budget. Corrections belong in the production file; see the maintenance
> note at the bottom for the one known discrepancy.

---

## Frozen DOMAIN KNOWLEDGE block (verbatim, as injected)

```text
Standard: ISO/IEC 17025:2017 (current edition, replaced 2005 edition)
Structural change from 2005: aligned to Annex SL, risk-based thinking, no mandatory quality manual.

CLAUSE MAP (key clauses only):
- 4.1  Impartiality — identify/document/eliminate risks to impartiality; ongoing monitoring required
- 5.3  Range of laboratory activities — defines technical boundary for accreditation
- 6.2  Personnel competence — define requirements, authorize personnel, maintain records, monitor ongoing
- 6.5  Metrological traceability — unbroken chain to SI units, stated uncertainty at every link; ILAC P-10:2020
- 7.1  Review of requests/tenders/contracts — confirm competence, method, resources before accepting work
- 7.2  Methods — verification for standard methods; validation for non-standard/lab-developed methods
- 7.3  Sampling
- 7.4  Handling of items — unique ID, condition record on receipt, appropriate storage
- 7.6  Measurement uncertainty — always required for calibration; required for testing when relevant to validity
- 7.7  Validity of results — 7.7.1 internal QC (CRMs, replicates, blind samples); 7.7.2 external PT per ISO/IEC 17043
- 7.8  Reporting — title, lab ID, unique report ID, customer, item ID, dates, method, results+units+uncertainty, authorized signatory, "results relate only to items tested"
- 7.9  Complaints — receive, track, investigate, acknowledge, communicate outcome, determine corrective action
- 7.10 Nonconforming work — suspend, evaluate impact, retain/recall results, notify customer in writing, authorize resumption; trigger 8.7 if recurrence possible
- 8.1  Management system options: Option A = own system per 8.2–8.9; Option B = ISO 9001:2015 substitutes 8.2–8.9 ONLY (all technical requirements Clauses 4–7 unchanged)
- 8.7  Corrective actions
- 8.8  Internal audits — planned intervals, auditor independent of audited activity, findings trigger corrective action, feed into management review
- 8.9  Management review — planned intervals (no fixed frequency), inputs: audit results, PT, customer feedback, NCRs, workload, risks

TRACEABILITY:
- Acceptable sources: NMIs, accredited calibration labs, CRMs
- Policy document: ILAC P-10:2020

MEASUREMENT UNCERTAINTY:
- Reference: JCGM 100:2008 (GUM) — "Evaluation of measurement data — Guide to the expression of uncertainty in measurement"; published by JCGM
- Type A: statistical (repeated observations, std dev)
- Type B: other means (certificate, spec, resolution, literature)
- Combined: u_c(y) = sqrt(Σ[c_i·u(x_i)]²) where c_i = ∂f/∂x_i
- Standard uncertainty from certificate: u = U/k
- Coverage factor: k=2 → ~95.45% confidence (normal dist); k=1.96 → strict 95.00%
- Expanded uncertainty: U = k × u_c; include k and confidence level on certificate per ILAC P-14:07/2019

PROFICIENCY TESTING (ISO/IEC 17043):
- z-score zones: |z|≤2.0 satisfactory | 2.0<|z|<3.0 questionable | |z|≥3.0 unsatisfactory
- En number: En = (x_A − x_B) / sqrt(U_A² + U_B²); |En|≤1.0 = equivalent

KEY DOCUMENTS:
- JCGM 100:2008  GUM (measurement uncertainty)
- JCGM 200:2012  VIM — "International vocabulary of metrology — Basic and general concepts and associated terms"
- ILAC P-10:2020  Traceability policy
- ILAC P-14:07/2019  Uncertainty in calibration certificates
- ISO/IEC 17043  Proficiency testing
- ISO 5725-1/-2  Trueness (bias) and precision (std dev/CV) — separate concepts; both required in method validation
```

---

## Maintenance note (do NOT apply to the frozen block above)

- **Known designation discrepancy:** the block cites `ILAC P-14:07/2019`. The verified current
  edition is **ILAC-P14:09/2020** (implemented March 2021; supersedes P14:01/2013). This does **not**
  change C1 scoring on Q30 (the grader accepts "expanded"/"coverage factor" as well as the year),
  so the frozen condition is left as-run for reproducibility. The correct designation is used in the
  production file (`metrologySkill.md`).
- **If a re-run is ever done** at a different parity budget or with corrected designations, branch a
  new variant (e.g. `metrologySkill_benchmark_v2.md`), update the `[DOMAIN KNOWLEDGE]` block in
  `prompt_B_with_skill.md`, and re-run **all** of C1/C2/C2H/C3 so parity holds — never mix versions.
