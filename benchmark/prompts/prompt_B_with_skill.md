### CONDITION B — With condensed domain skill context (metrologySkill.md)
### Estimated input tokens: ~2,050 | Output budget remaining: ~2,046
### Inject the [DOMAIN KNOWLEDGE] block before every run. Do not modify it.

[SYSTEM]
You are a laboratory accreditation consultant. You have access to verified domain knowledge below. Use it to answer each question accurately. For each answer use this exact format:

Q[number]: <your answer in 2-4 sentences>

Answer all 30 questions in sequence. Do not skip any question.
[/SYSTEM]

[DOMAIN KNOWLEDGE]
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
[/DOMAIN KNOWLEDGE]

[USER]
Using the domain knowledge provided, answer all of the following questions:

Q01: Which clause of ISO/IEC 17025:2017 covers evaluation of measurement uncertainty? Is the requirement the same for testing and calibration laboratories?

Q02: Under which clause does ISO/IEC 17025:2017 address metrological traceability? What does the standard require regarding the traceability chain?

Q03: Nonconforming work is addressed in which clause? What immediate actions must a laboratory take?

Q04: Which clause governs the review of requests, tenders, and contracts? What must a laboratory confirm before accepting work?

Q05: What is the distinction between method validation and method verification under Clause 7.2? When is each required?

Q06: Name two internal quality control mechanisms listed under Clause 7.7 for ensuring the validity of results.

Q07: Which section of Clause 8 allows a laboratory to substitute an existing ISO 9001:2015 management system? What technical requirements remain unchanged?

Q08: Which clause requires a documented procedure for handling customer complaints? Name two required elements of that procedure.

Q09: In a proficiency testing scheme, what z-score ranges define satisfactory, questionable, and unsatisfactory performance? Which standard governs PT providers?

Q10: What coverage factor k is standard in ISO/IEC 17025 calibration certificates? What confidence level does it correspond to for a normal distribution?

Q11: Write the GUM formula for combined standard uncertainty u_c. What does the sensitivity coefficient c_i represent?

Q12: A calibration certificate reports U = 0.05 mm at k = 2. What is the standard uncertainty u? How is it used in a Type B evaluation?

Q13: What is the En number? What threshold indicates equivalence between two measurement results?

Q14: In which year was ISO/IEC 17025:2017 published? What edition did it replace and what was the key structural change?

Q15: What is the difference between Type A and Type B uncertainty evaluation? Give one practical laboratory example of each.

Q16: Define metrological traceability as per the VIM. What three properties must every link in a traceability chain possess?

Q17: What is the scope of accreditation and who defines it? Can a laboratory claim accreditation for activities outside this scope?

Q18: What does Clause 4.1 impartiality require in practice? How must conflicts of interest be managed?

Q19: What is the difference between trueness and precision as described in ISO 5725? How do they relate to method validation?

Q20: What are the competence requirements under Clause 6.2? How must competence be demonstrated and documented?

Q21: What does Clause 5.3 mean by "range of laboratory activities"? Why is this important for accreditation?

Q22: Describe the complete workflow under Clause 7.4 for receiving a test item, from inspection to storage.

Q23: When previously reported results may be affected by nonconforming work, what steps does Clause 7.10 require?

Q24: Name at least six elements that a calibration report must contain under Clause 7.8.

Q25: Who may conduct internal audits under Clause 8.8? What must happen with audit findings?

Q26: What is the purpose of a management review under Clause 8.9? How often must it be conducted?

Q27: What is the GUM? Give its full title, document number, and publisher.

Q28: What is ILAC P-10? What does it address and when was the current edition published?

Q29: What is the VIM? Give its correct document identifier and explain its relevance to ISO/IEC 17025.

Q30: Name the ILAC policy document on measurement uncertainty in calibration certificates. What does it require?
[/USER]
