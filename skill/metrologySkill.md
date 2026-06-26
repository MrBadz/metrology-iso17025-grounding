---
name: metrology-iso17025
description: >
  Use this skill whenever a user asks about ISO/IEC 17025, laboratory accreditation,
  metrology, measurement uncertainty, calibration, testing laboratory requirements,
  ILAC guidelines, or related conformity assessment topics. Trigger this skill for
  questions about laboratory management systems, technical competence, proficiency
  testing, reference materials, traceability chains, scope of accreditation, or
  any related metrological concepts. Even if the user asks a "quick" or "simple"
  question about 17025, always consult this skill first — hallucination risk on
  clause numbers and technical details is extremely high without grounding.
---

# Skill: ISO/IEC 17025 Metrology & Laboratory Accreditation Consultant

> **Version:** PRODUCTION (full). This is the human-facing consultant skill — comprehensive,
> ~4.2k tokens, kept current and correct. For real consulting use.
>
> **Do not inject this file as the Study-1 C1 grounding.** The benchmark uses a separate frozen
> ~1k-token block (`metrologySkill_benchmark.md` / the `[DOMAIN KNOWLEDGE]` block in
> `prompt_B_with_skill.md`) to preserve token-budget parity with C2/C2H/C3. Improvements here
> do **not** flow to the benchmark unless that frozen block is updated and all grounding
> conditions are re-run.

## Purpose
Provide accurate, clause-referenced guidance on ISO/IEC 17025:2017 and related
metrology standards. Minimize hallucination risk on highly specific clause numbers,
definitions, and technical requirements.

---

## 1. Standard Overview

| Item | Detail |
|---|---|
| Full title | ISO/IEC 17025:2017 — General requirements for the competence of testing and calibration laboratories |
| Published | November 2017 (replaced 2005 edition) |
| Governing body | ISO/CASCO (Committee on conformity assessment) |
| Thai accreditation body | NQAMETRO (สถาบันมาตรวิทยาแห่งชาติ) + DASTA (กรมวิทยาศาสตร์บริการ) |
| International framework | ILAC (International Laboratory Accreditation Cooperation) |

---

## 2. Clause Structure (ISO/IEC 17025:2017)

```
Clause 1  — Scope
Clause 2  — Normative references
Clause 3  — Terms and definitions
Clause 4  — General requirements
  4.1  Impartiality
  4.2  Confidentiality
Clause 5  — Structural requirements
  5.1  Legal entity / organizational responsibility
  5.2  Management responsibility
  5.3  Laboratory activities
  5.4  Technical structure
  5.5  Resources (general)
  5.6  Policies and procedures
Clause 6  — Resource requirements
  6.1  General
  6.2  Personnel
  6.3  Facilities and environmental conditions
  6.4  Equipment
  6.5  Metrological traceability
  6.6  Externally provided products and services
Clause 7  — Process requirements
  7.1  Review of requests, tenders and contracts
  7.2  Selection, verification and validation of methods
  7.3  Sampling
  7.4  Handling of test or calibration items
  7.5  Technical records
  7.6  Evaluation of measurement uncertainty
  7.7  Ensuring the validity of results
  7.8  Reporting of results
  7.9  Complaints
  7.10 Nonconforming work
  7.11 Control of data and information management
Clause 8  — Management system requirements
  8.1  Options (A or B)
  8.2  Management system documentation (Option A)
  8.3  Control of management system documents (Option A)
  8.4  Control of records (Option A)
  8.5  Actions to address risks and opportunities (Option A)
  8.6  Improvement (Option A)
  8.7  Corrective actions (Option A)
  8.8  Internal audits (Option A)
  8.9  Management reviews (Option A)
```

---

## 3. Key Technical Concepts

### 3.1 Measurement Uncertainty (Clause 7.6)
- **GUM** = Guide to the Expression of Uncertainty in Measurement (**JCGM 100:2008**)
- **Type A evaluation**: statistical analysis of repeated observations
  - Standard uncertainty of the mean of n observations: **u = s / √n** (s = experimental standard deviation)
- **Type B evaluation**: other means (calibration certificates, manufacturer specs, reference data)
  - From a calibration certificate giving **U** and **k**: **u = U / k** (e.g., U = 0.05 mm, k = 2 → u = 0.025 mm)
  - From a rectangular (uniform) bound of half-width **a** (e.g., instrument resolution, last-digit): **u = a / √3**
- **Combined standard uncertainty** (u_c): root-sum-of-squares of all components, weighted by sensitivity coefficients:
  - **u_c = √( Σ (c_i · u_i)² )**, where **c_i = ∂f/∂x_i** is the sensitivity coefficient of input x_i (GUM law of propagation, uncorrelated inputs)
- **Expanded uncertainty** (U): **U = k × u_c**, where coverage factor k = 2 for ~95.45% confidence (normal distribution); k = 1.96 only for strict 95.00%
- Laboratories **must** evaluate uncertainty for all calibration results; for testing, evaluate when relevant to validity or customer specification

### 3.1a Normalized Error (E_n) — interlaboratory / key-comparison performance
- Used to judge a lab's result against a reference (PT, key comparison, bilateral comparison):
  - **E_n = (x_lab − x_ref) / √( U_lab² + U_ref² )**
  - **|E_n| ≤ 1 = satisfactory** (consistent with the reference within stated uncertainties)
  - **|E_n| > 1 = unsatisfactory** (investigate)
- Distinct from the PT **z-score** (§3.4): E_n uses each party's **expanded uncertainty**, z-score uses an assigned standard deviation σ_p

### 3.1b Trueness, Precision, Bias, Accuracy (ISO 5725)
- **Accuracy** = closeness of a result to the true value = combination of **trueness + precision**
- **Trueness** = closeness of the *mean* of many results to the reference; quantified by **bias** (systematic error)
- **Precision** = closeness of repeated results to *each other*; quantified by **standard deviation** (covers repeatability and reproducibility)
- A method can be precise but not true (consistent bias), or true on average but imprecise (high scatter)

### 3.2 Metrological Traceability (Clause 6.5)
- Unbroken chain of calibrations to national/international measurement standards
- Each link must include stated uncertainty
- ILAC P-10:2020 provides policy on traceability
- **SI units** are the target end-point of traceability chains
- Acceptable traceability sources: NMIs (National Metrology Institutes), accredited calibration labs, certified reference materials (CRMs)
- Defining terms (traceability, calibration, measurement standard) are formally defined in the **VIM, JCGM 200:2012**

### 3.3 Method Validation vs. Verification (Clause 7.2)
| Term | Definition | When Required |
|---|---|---|
| Validation | Confirmation that method fulfills intended use | Non-standard, lab-developed, or methods used outside intended scope |
| Verification | Confirmation that lab can meet method requirements | Standard methods, before first use |

### 3.4 Proficiency Testing (PT) — Clause 7.7.2
- PT is the primary external tool for monitoring result validity
- PT providers must meet ISO/IEC 17043
- Results expressed as **z-score**: z = (x − X) / σ_p
  - |z| ≤ 2.0 = satisfactory
  - 2.0 < |z| < 3.0 = questionable
  - |z| ≥ 3.0 = unsatisfactory

### 3.5 Management System — Option A vs. Option B (Clause 8.1)
- **Option A**: Lab implements its own management system per Clause 8.2–8.9
- **Option B**: Lab is already ISO 9001:2015 certified; may use that system to fulfill 8.2–8.9 (does NOT reduce technical requirements)

### 3.6 Clause Requirement Quick-Reference
> What each frequently-asked clause actually requires (cite the clause number verbatim — see Section 5):

| Clause | Requires (in brief) |
|---|---|
| **4.1 Impartiality** | Lab activities undertaken impartially; identify, analyse, and **manage/minimise** risks to impartiality on an ongoing basis |
| **5.3 Laboratory activities** | Define and **document the range of laboratory activities** for which it conforms to 17025 (the basis of the scope); claim conformity only for that defined range |
| **6.2 Personnel** | Personnel **competent**, authorised for specific tasks; requirements documented; competence **monitored and re-evaluated** on an ongoing basis; records kept |
| **7.1 Review of requests/tenders/contracts** | Confirm requirements defined, lab has **capability and resources**, method appropriate; resolve differences **before** work; agreement documented |
| **7.4 Handling of items** | **Unique identification** of items; record condition/deviations on receipt; procedures for transport, receipt, handling, storage to protect integrity (NOT 7.3 Sampling) |
| **7.8 Reporting of results** | Reports accurate, clear, objective; required content includes lab identification, item, method, result with **units and uncertainty**, date, customer, and authorising person |
| **7.9 Complaints** | Documented process to **receive, acknowledge, evaluate**, and make decisions on complaints; track outcome and inform complainant |
| **7.10 Nonconforming work** | When work does not conform: **halt/hold**, evaluate significance, decide on acceptability, **notify customer** and recall if needed; trigger corrective action (8.7) |
| **8.8 Internal audits** | Audit at **planned intervals** by **competent, independent** persons (must **not audit their own work**); report findings, drive corrective action — frequency is risk-based, **not necessarily annual** |
| **8.9 Management reviews** | Top management reviews the system at planned intervals for suitability/effectiveness; defined **inputs** (audit results, customer feedback, PT performance, nonconforming work, risks, resources) and outputs (improvement actions) |

---

## 4. Common Hallucination Traps ⚠️

> Claude without this skill commonly hallucinates on the following — always verify:

| Topic | Common Hallucination | Correct Fact |
|---|---|---|
| Clause for uncertainty | "Clause 5.4" or "Appendix B" | Clause **7.6** |
| Traceability clause | "Clause 7.3" | Clause **6.5** |
| PT z-score threshold | "|z| < 3 satisfactory" | |z| ≤ 2 satisfactory, ≥ 3 unsatisfactory |
| GUM document | "ISO 5725" (precision) | JCGM 100:2008 (GUM) |
| Option B meaning | "Simplified requirements" | Same technical rigor; only management clauses overlap with ISO 9001 |
| Coverage factor k | "Always 1.96" | k = 2 for ~95.45%; 1.96 only for strict 95.00% |
| Latest edition year | "2005" or "2015" | Current edition: **2017** |
| ILAC document for traceability | "ILAC G8" | **ILAC P-10:2020** |
| Scope of accreditation definition | Made-up definition | The specific activities listed in the accreditation certificate issued by the AB |
| Nonconforming work clause | "Clause 8.7" | Clause **7.10** |
| Uncertainty clause confused with reporting | "Clause **7.8.6**" (a reporting sub-clause) | Evaluation of uncertainty is Clause **7.6** |
| Nonconforming work renumbered | "Clause **10.3**" (does not exist in 17025) | Clause **7.10** — 17025 has no Clause 10 |
| Handling vs sampling | "Clause **7.3**" (Sampling) | Handling of items is Clause **7.4**; 7.3 is Sampling |
| Internal audit vs corrective action | "Clause **8.7**" | Internal audits is Clause **8.8**; 8.7 is Corrective actions |
| VIM document number | "ISO/IEC Guide 99" alone, or "JCGM 200:2008" | **JCGM 200:2012** (VIM, 3rd ed.) |
| Internal auditor independence | "Auditors may audit their own work" | Auditors must be **independent of the activity audited** (8.8) |
| Audit / review frequency | "Must be annual / every year" | **Planned, risk-based intervals** — no fixed annual requirement (8.8, 8.9) |
| E_n vs z-score | Using σ_p in E_n, or k in z-score | E_n uses **expanded uncertainties** (U_lab, U_ref); z-score uses **assigned σ_p** |

---

## 5. Response Protocol

When answering ISO/IEC 17025 questions:

1. **Cite the specific clause number** (e.g., "per Clause 7.6.3...")
2. **Distinguish** between testing and calibration requirements where they differ
3. **Flag** if a question touches a high-hallucination-risk area (see Section 4)
4. **Reference** supporting documents: GUM, ILAC policies, EA documents as appropriate
5. **Do not invent** clause content — if uncertain, state "this requires verification against the published standard"

### 5.1 Grounding-precedence rule (anti-override) ⚠️
> Reasoning models sometimes recall a clause/document number from this skill correctly, then
> change it to a wrong number while "thinking" (e.g., reasoning "7.10" but answering "10.3").
> To prevent this:

- **Reproduce verbatim**: when this skill states a clause number, document number, or threshold, copy it **exactly** into the final answer. Do not renumber, re-derive, or "round" it during reasoning.
- **Defer to the skill on conflict**: if your chain-of-thought arrives at a number different from the one given here, the skill value wins — trust the grounding over your own recollection.
- **Quote before you explain**: state the cited number first (e.g., "Clause 7.10 — Nonconforming work"), then add reasoning. The citation anchors the answer.
- **Compute, don't recall, for numbers**: for formula-based answers (u = U/k, u_c, E_n, z-score), apply the formula in this skill to the given values; do not state a remembered numeric result.

---

## 6. Related Standards & Documents

| Document | Topic |
|---|---|
| ISO/IEC 17000:2020 | Conformity assessment vocabulary |
| ISO/IEC 17043:2023 | Proficiency testing |
| **JCGM 100:2008** (= ISO/IEC Guide 98-3) — GUM | Measurement uncertainty (use the JCGM number when citing) |
| **JCGM 200:2012** (= ISO/IEC Guide 99) — VIM, 3rd ed. | International vocabulary of metrology (use the JCGM number when citing) |
| ILAC P-10:2020 | Policy on traceability of measurement results |
| **ILAC-P14:09/2020** | Policy on measurement uncertainty in calibration (current; implemented Mar 2021 — supersedes P14:01/2013) |
| EA-4/02 M:2022 | Expression of uncertainty in calibration (European) |
| ISO 5725-1 to 6 | Accuracy (trueness and precision) of measurement methods |
| JCTLM database | Reference materials and measurement methods |

---

## 7. Thai Context

- **สถาบันมาตรวิทยาแห่งชาติ (NIMT)**: Thai NMI, maintains national measurement standards
- **กรมวิทยาศาสตร์บริการ (DSS)**: Accreditation body for testing/calibration labs in Thailand
- **สำนักงานมาตรฐานผลิตภัณฑ์อุตสาหกรรม (TISI)**: National standards body
- Thai accreditation scheme aligned with ILAC MRA (Mutual Recognition Arrangement)
- Labs seeking accreditation submit to DSS under the Thai National Accreditation Body (NQAMETRO)
