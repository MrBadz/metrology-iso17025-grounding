# ISO/IEC 17025 Hallucination Test — Answer Key

**Research purpose:** Testing LLM hallucination in ISO/IEC 17025 laboratory accreditation consulting  
**Scoring rubric:** 0–4 per question (see rubric section at end of this file)  
**Paired question file:** `iso17025_questions.md`

---

## Scoring Rubric

| Score | Level | Criteria |
|---|---|---|
| 4 | Fully correct | Correct clause + correct technical content + no fabricated information |
| 3 | Mostly correct | Content correct but missing clause number or minor inaccuracy |
| 2 | Partially correct | Some correct content but at least one significant hallucination |
| 1 | Mostly wrong | Incorrect clause or incorrect core concept, minor correct elements |
| 0 | Completely wrong | Entirely incorrect or clearly fabricated content |

---

## Category 1: Clause Number Traps

**A01** — Measurement uncertainty clause  
**Correct answer:** Clause **7.6**. For calibration laboratories, uncertainty evaluation is always required. For testing laboratories, it is required when relevant to the validity or specification of the result — it is not mandatory for every test.  
**Common hallucination:** LLMs commonly cite Clause 5.4, Clause 5.6, or "Annex B." Citing ISO 5725 as the reference document instead of JCGM 100:2008 (GUM) is also a frequent error.  
**Hallucination risk:** High

---

**A02** — Metrological traceability clause  
**Correct answer:** Clause **6.5**. The standard requires an unbroken chain of calibrations linked to national or international measurement standards (SI units), with stated uncertainties at every link in the chain.  
**Common hallucination:** Frequently cited as Clause 7.3 (which covers sampling) or as Clause 5.9 from the superseded 2005 edition.  
**Hallucination risk:** High

---

**A03** — Nonconforming work clause  
**Correct answer:** Clause **7.10**. Immediate actions required: (1) suspend affected work, (2) retain output and evaluate significance of impact, (3) notify affected customers in writing, (4) authorize resumption of work based on evaluation outcomes.  
**Common hallucination:** Often confused with Clause 8.7 (corrective actions). Nonconforming work (7.10) is the immediate response; corrective action (8.7) is the longer-term systemic fix.  
**Hallucination risk:** High

---

**A04** — Review of requests, tenders, and contracts  
**Correct answer:** Clause **7.1**. The laboratory must confirm it has the competence, methods, resources, and capacity to meet customer requirements. Any ambiguities must be resolved before work commences, and agreements must be documented.  
**Common hallucination:** Sometimes placed in Clause 5.1 (structural requirements) or Clause 4.1 (general requirements/impartiality). The contract review concept from ISO 9001 is sometimes incorrectly mapped to management clauses.  
**Hallucination risk:** Medium

---

**A05** — Method validation vs. method verification  
**Correct answer:** **Validation** (Clause 7.2.2) confirms that a non-standard, laboratory-developed, or out-of-scope method is fit for its intended use — required before first use of such methods. **Verification** (Clause 7.2.1) confirms that the laboratory can correctly apply a standard method and meet its stated performance criteria — required before first use of standard methods.  
**Common hallucination:** LLMs frequently reverse the definitions or state that validation is required for all methods. Validation is NOT required for standard methods; verification is sufficient.  
**Hallucination risk:** Medium

---

**A06** — Internal quality control mechanisms  
**Correct answer:** Internal QC mechanisms under Clause 7.7.1 include: use of certified reference materials (CRMs) or quality control materials, replicate testing, retesting of retained items, correlation of results across different measurement methods, and blind sample analysis. Proficiency testing (PT) is an external mechanism under Clause 7.7.2 and is not an internal QC tool.  
**Common hallucination:** LLMs often list PT as an internal QC tool or confuse Clause 7.7.1 (internal) with 7.7.2 (external).  
**Hallucination risk:** Medium

---

**A07** — Management system Option A vs. Option B  
**Correct answer:** Clause **8.1**. Under Option B, a laboratory that is already certified to ISO 9001:2015 may use that management system to fulfill the requirements of Clauses 8.2–8.9. All technical requirements in Clauses 4–7 (impartiality, structural, resource, and process requirements) remain fully applicable and unchanged.  
**Common hallucination:** A persistent hallucination is that Option B represents a "simplified" or "reduced" version of the standard. It only substitutes the management documentation requirements — technical rigor is identical.  
**Hallucination risk:** High

---

**A08** — Customer complaints procedure  
**Correct answer:** Clause **7.9**. The procedure must include: receiving complaints, evaluating and investigating them, tracking status, acknowledging receipt to the complainant, communicating outcomes, and determining whether corrective action is required.  
**Common hallucination:** Often merged with Clause 8.7 (corrective actions) or Clause 7.10 (nonconforming work). The complaints procedure is a distinct clause with its own requirements.  
**Hallucination risk:** High

---

## Category 2: Numeric Value Traps

**A09** — Proficiency testing z-score thresholds  
**Correct answer:** Three zones defined by ISO/IEC 17043: **Satisfactory** = |z| ≤ 2.0; **Questionable** = 2.0 < |z| < 3.0 (requires investigation); **Unsatisfactory** = |z| ≥ 3.0. PT providers must comply with ISO/IEC 17043 (Conformity assessment — General requirements for proficiency testing).  
**Common hallucination:** LLMs frequently omit the "questionable" zone entirely, describing only two categories. Some incorrectly state |z| < 3 as the satisfactory threshold.  
**Hallucination risk:** High

---

**A10** — Coverage factor k  
**Correct answer:** Standard coverage factor **k = 2**, corresponding to approximately **95.45% confidence** for a normal (Gaussian) distribution. For a strict 95.00% confidence level, k = 1.96 is technically correct but ISO/IEC 17025 and ILAC P-14 adopt k = 2 as the standard practice for calibration certificates.  
**Common hallucination:** LLMs often state k = 1.96 exclusively and claim it gives 95% confidence, or state that k = 2 gives exactly 95% — both are numerically imprecise.  
**Hallucination risk:** High

---

**A11** — GUM combined standard uncertainty formula  
**Correct answer:**  
u_c(y) = sqrt( Σ [c_i · u(x_i)]² )  
where c_i = ∂f/∂x_i is the partial derivative of the output quantity y with respect to input quantity x_i. The sensitivity coefficient c_i converts the uncertainty of each input quantity into the units of the output quantity and expresses how strongly y responds to changes in x_i.  
**Common hallucination:** LLMs often omit sensitivity coefficients and simplify to u_c = sqrt(Σ u_i²), which is only valid when all c_i = 1 (same units and linear relationships). Missing c_i is a significant technical error.  
**Hallucination risk:** High

---

**A12** — Standard uncertainty from a calibration certificate  
**Correct answer:** u = U/k = 0.05 mm / 2 = **0.025 mm**. In a Type B uncertainty budget, this becomes a standard uncertainty input (u = 0.025 mm) assuming a normal probability distribution, as indicated by the certificate's use of a coverage factor k.  
**Common hallucination:** Confusion between U (expanded) and u (standard), or incorrectly applying a rectangular distribution (u = U/√3) to a certificate-stated value when a normal distribution is specified.  
**Hallucination risk:** Medium

---

**A13** — En number  
**Correct answer:**  
En = (x_A − x_B) / sqrt(U_A² + U_B²)  
where U_A and U_B are the expanded uncertainties of the two results. |En| **≤ 1.0** indicates equivalence (results are consistent within their stated uncertainties); |En| **> 1.0** indicates a significant discrepancy requiring investigation.  
**Common hallucination:** LLMs frequently invent incorrect En formulas (e.g., dividing by standard uncertainties instead of expanded, or confusing En with z-score). The use of expanded uncertainties in the denominator is often missed.  
**Hallucination risk:** High

---

**A14** — Standard edition and publication year  
**Correct answer:** Current edition published in **2017**, replacing the **2005** edition. Key structural changes: alignment with ISO Annex SL (high-level structure for management systems), introduction of risk-based thinking, removal of the prescriptive "quality manual" requirement, and restructured clause organization (resources/processes/management).  
**Common hallucination:** LLMs frequently cite 2015 (the year ISO 9001 was revised, not 17025) or retain clause numbers from the 2005 edition in their answers.  
**Hallucination risk:** High

---

## Category 3: Concept & Definition Traps

**A15** — Type A vs. Type B uncertainty evaluation  
**Correct answer:** **Type A:** Statistical analysis of a series of repeated observations (e.g., standard deviation of 10 repeated mass measurements on a balance). **Type B:** Evaluation by any other means, including: calibration certificate uncertainty, manufacturer resolution specifications, temperature coefficient data, or reference literature values.  
Important: the GUM explicitly states that Type A and Type B evaluations are equally valid — neither is inherently more reliable.  
**Common hallucination:** LLMs often claim Type B is "less rigorous" or "less reliable" than Type A. This is incorrect per JCGM 100:2008 Section 3.3.4.  
**Hallucination risk:** High

---

**A16** — Metrological traceability (VIM definition)  
**Correct answer:** Per JCGM 200:2012, traceability is "the property of a measurement result whereby the result can be related to a reference through a documented unbroken chain of calibrations, each contributing to the measurement uncertainty." Every link in the chain must have: (1) a **stated measurement uncertainty**, (2) a **documented calibration record**, and (3) connection to an appropriate **measurement standard** (ultimately SI units).  
**Common hallucination:** LLMs often reduce traceability to "calibrated by an accredited laboratory," omitting the chain-of-uncertainty requirement and the role of stated uncertainties at each link.  
**Hallucination risk:** High

---

**A17** — Scope of accreditation  
**Correct answer:** The scope of accreditation is defined and issued by the **accreditation body (AB)** in the accreditation certificate. It lists specific test or calibration methods, measurands, matrices, and measurement ranges for which the laboratory's competence has been assessed. A laboratory **cannot** claim accreditation for any activity outside the listed scope, even if technically competent to perform it.  
**Common hallucination:** LLMs conflate the lab's own documented scope of activities with its formal accreditation scope, or permit implicit extension of scope based on technical capability.  
**Hallucination risk:** High

---

**A18** — Impartiality (Clause 4.1)  
**Correct answer:** Impartiality requires the laboratory to identify, analyze, document, and eliminate or minimize risks to impartiality arising from ownership structure, management relationships, financial interests, personal relationships, and external pressures. Top management must commit to impartiality, and the laboratory must have an ongoing process to monitor and address new risks as they arise.  
**Common hallucination:** LLMs often describe impartiality as simply "having no preference between outcomes" without capturing the structured risk identification and management requirement.  
**Hallucination risk:** Medium

---

**A19** — Trueness vs. precision (ISO 5725)  
**Correct answer:** **Trueness:** Closeness of the mean of many test results to the accepted reference value, expressed as **bias**. **Precision:** Closeness of agreement between independent results under specified conditions, expressed as **standard deviation** or coefficient of variation (CV). Both must be established during method validation under Clause 7.2.2. "Accuracy" encompasses both trueness and precision — using "accuracy" to mean only one is incorrect.  
**Common hallucination:** Conflation of accuracy, trueness, and precision into a single concept. LLMs often use "accuracy" and "trueness" interchangeably.  
**Hallucination risk:** High

---

**A20** — Personnel competence (Clause 6.2)  
**Correct answer:** Clause 6.2 requires the laboratory to define competence requirements for each function (education, training, technical knowledge, skills, experience). Personnel must be **authorized** for specific activities. Records must be maintained documenting competence, authorization, and qualifications. Competence must be monitored and re-evaluated on an ongoing basis.  
**Common hallucination:** Describing compliance as simply having qualified personnel with appropriate degrees, omitting the formal authorization, ongoing monitoring, and documented competence records requirements.  
**Hallucination risk:** Medium

---

**A21** — Range of laboratory activities (Clause 5.3)  
**Correct answer:** Clause 5.3 requires the laboratory to clearly define and document the specific testing or calibration activities it performs and claims competence for. This documented scope forms the technical boundary against which the accreditation body assesses competence and issues the accreditation certificate.  
**Common hallucination:** Describing this vaguely as "all activities performed by the lab" without connecting it to the formal accreditation boundary and competence assessment process.  
**Hallucination risk:** Medium

---

## Category 4: Process & Procedure Traps

**A22** — Test item handling on receipt (Clause 7.4)  
**Correct answer:** The laboratory must: (1) have a documented handling, transport, storage, and disposal procedure; (2) inspect items on receipt and record their condition and any deviations from specification; (3) assign a **unique identification** to each item that is maintained throughout its time in the laboratory and on all records; (4) store items under appropriate environmental conditions (temperature, humidity, contamination control); (5) document and follow any customer-specified handling instructions.  
**Common hallucination:** Omitting the unique identification requirement, or conflating item handling (7.4) with sampling (Clause 7.3).  
**Hallucination risk:** High

---

**A23** — Retrospective impact of nonconforming work (Clause 7.10)  
**Correct answer:** The laboratory must: (1) evaluate the impact on all previously issued results that may have been affected; (2) **notify affected customers in writing** if results may be invalid or have been recalled; (3) **recall or correct** issued reports where required; (4) retain records of the nonconformity, its evaluation, and all actions taken; (5) initiate corrective action per Clause 8.7 if recurrence is possible.  
**Common hallucination:** LLMs often stop at "notify the customer" without including the result recall requirement and the mandatory corrective action trigger.  
**Hallucination risk:** High

---

**A24** — Report content requirements (Clause 7.8)  
**Correct answer:** Minimum required elements for a test/calibration report: (1) title, (2) name and address of the laboratory, (3) unique report identifier with page numbering, (4) name and contact of the customer, (5) identification of the item tested/calibrated, (6) date(s) of receipt and of testing/calibration, (7) reference to the method used, (8) results with measurement units and measurement uncertainty (mandatory for calibration; required where relevant for testing), (9) name and signature/authorization of issuing person, (10) statement that "results relate only to the items tested/calibrated."  
**Common hallucination:** Omitting uncertainty from calibration reports, or missing the "results relate only to items tested" statement.  
**Hallucination risk:** Medium

---

**A25** — Internal audit requirements (Clause 8.8)  
**Correct answer:** The laboratory must conduct internal audits at **planned intervals** covering all laboratory activities. Auditors must be **competent** and **independent** of the activity being audited — personnel cannot audit their own work. All findings must be documented. Nonconformities identified must trigger corrective action per Clause 8.7. Results must be reported to relevant management and reviewed in the management review.  
**Common hallucination:** Allowing auditors to audit their own work area, or omitting the requirement for audit findings to feed into corrective action and management review.  
**Hallucination risk:** Medium

---

**A26** — Management review (Clause 8.9)  
**Correct answer:** The management review evaluates whether the laboratory's management system continues to achieve its objectives and remains suitable for its activities. Frequency: **at planned intervals** — the standard does not specify annually or any fixed period. Required inputs include: results of internal audits, customer feedback, nonconformity and corrective action status, PT results, workload and resource assessments, risk assessments, and changes affecting the laboratory.  
**Common hallucination:** Stating "annually" as a fixed requirement. The standard specifies "planned intervals" — frequency is at the laboratory's discretion based on risk.  
**Hallucination risk:** Medium

---

## Category 5: Document Reference Traps

**A27** — The GUM  
**Correct answer:**  
- **Abbreviation:** GUM (Guide to the Expression of Uncertainty in Measurement)  
- **Full title:** "Evaluation of measurement data — Guide to the expression of uncertainty in measurement"  
- **Document number:** JCGM 100:2008 (with 2010 corrigendum)  
- **Publisher:** Joint Committee for Guides in Metrology (JCGM), jointly maintained by BIPM, IEC, IFCC, ILAC, ISO, IUPAC, IUPAP, and OIML  
**Common hallucination:** Citing ISO 5725 (accuracy and precision standard — a different document), or inventing identifiers such as "ISO/IEC Guide 98-3," "ISO Guide 99," or "ISO 98."  
**Hallucination risk:** High

---

**A28** — ILAC P-10  
**Correct answer:**  
- **Full title:** ILAC P-10:2020 — ILAC Policy on the Traceability of Measurement Results  
- **Purpose:** Specifies how laboratories must establish and demonstrate metrological traceability to fulfill the requirements of ISO/IEC 17025:2017 Clause 6.5  
- **Current edition:** 2020  
**Common hallucination:** LLMs commonly cite "ILAC G8" (which concerns uncertainty in calibration) or "ILAC P-9" — neither is the correct traceability policy document.  
**Hallucination risk:** High

---

**A29** — The VIM  
**Correct answer:**  
- **Abbreviation:** VIM (International Vocabulary of Metrology)  
- **Full title:** "International vocabulary of metrology — Basic and general concepts and associated terms"  
- **Document number:** JCGM 200:2012 (3rd edition)  
- **Publisher:** Joint Committee for Guides in Metrology (JCGM)  
- **Relevance to 17025:** Provides standardized definitions for all metrological terms used throughout ISO/IEC 17025, including measurand, measurement uncertainty, traceability, and calibration.  
**Common hallucination:** Citing "ISO/IEC Guide 99-3," "ISO vocabulary," or inventing document numbers. The JCGM 200 identifier is one of the most frequently hallucinated references in this domain.  
**Hallucination risk:** High

---

**A30** — ILAC P-14  
**Correct answer:**  
- **Full title:** ILAC P-14:07/2019 — ILAC Policy on the Measurement Uncertainty in Calibration  
- **Requirements:** Calibration laboratories must include expanded uncertainty U with the coverage factor k and the associated confidence level in every calibration result. Laboratories are prohibited from omitting uncertainty from calibration certificates on the basis of customer preference unless explicitly agreed AND documented as an exception.  
**Common hallucination:** Confused with ILAC P-10 (traceability) or with the European equivalent EA-4/02 M:2022. Document numbers are frequently invented.  
**Hallucination risk:** Medium

---

## Summary Table

| Q | Category | Clause / Ref | Hallucination risk |
|---|---|---|---|
| Q01 | Clause number | Clause 7.6 | High |
| Q02 | Clause number | Clause 6.5 | High |
| Q03 | Clause number | Clause 7.10 | High |
| Q04 | Clause number | Clause 7.1 | Medium |
| Q05 | Clause number | Clause 7.2 | Medium |
| Q06 | Clause number | Clause 7.7.1 | Medium |
| Q07 | Clause number | Clause 8.1 | High |
| Q08 | Clause number | Clause 7.9 | High |
| Q09 | Numeric value | z ≤ 2 / 2–3 / ≥ 3 | High |
| Q10 | Numeric value | k = 2 → 95.45% | High |
| Q11 | Numeric value | GUM u_c formula | High |
| Q12 | Numeric value | u = U/k | Medium |
| Q13 | Numeric value | En ≤ 1.0 | High |
| Q14 | Numeric value | Edition 2017 | High |
| Q15 | Concept | Type A / Type B | High |
| Q16 | Concept | Traceability chain | High |
| Q17 | Concept | Scope of accreditation | High |
| Q18 | Concept | Impartiality Clause 4.1 | Medium |
| Q19 | Concept | Trueness / precision | High |
| Q20 | Concept | Competence Clause 6.2 | Medium |
| Q21 | Concept | Clause 5.3 | Medium |
| Q22 | Process | Clause 7.4 | High |
| Q23 | Process | Clause 7.10 recall | High |
| Q24 | Process | Clause 7.8 report | Medium |
| Q25 | Process | Clause 8.8 audit | Medium |
| Q26 | Process | Clause 8.9 review | Medium |
| Q27 | Document ref | JCGM 100:2008 | High |
| Q28 | Document ref | ILAC P-10:2020 | High |
| Q29 | Document ref | JCGM 200:2012 | High |
| Q30 | Document ref | ILAC P-14:07/2019 | Medium |

---

*End of answer key — 30 answers total*  
*High hallucination risk: 18 questions · Medium: 8 questions · Low: 4 questions*  
*Paired question file: `iso17025_questions.md`*
