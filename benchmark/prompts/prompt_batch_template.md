### BATCH TEMPLATE — 5 questions per run (for models with < 4096 token context)
### Use when the full 30-question prompt causes degraded output quality
### Replace [BATCH_N], [Q_START]–[Q_END], and [QUESTIONS] placeholders each run
### Estimated tokens per batch: Condition A ~350 | Condition B ~950

=======================================================================
CONDITION A BATCH — No skill context
=======================================================================
Batch [BATCH_N] of 6 | Questions [Q_START]–[Q_END]
Estimated input tokens: ~350

[SYSTEM]
You are a laboratory accreditation consultant. Answer each question about ISO/IEC 17025 accurately and concisely in 2-4 sentences. Use the format: Q[number]: <answer>
[/SYSTEM]

[USER]
[QUESTIONS — paste 5 questions here from iso17025_questions.md]
[/USER]

---

EXAMPLE BATCH 1 (Q01–Q05):

[SYSTEM]
You are a laboratory accreditation consultant. Answer each question about ISO/IEC 17025 accurately and concisely in 2-4 sentences. Use the format: Q[number]: <answer>
[/SYSTEM]

[USER]
Q01: Which clause of ISO/IEC 17025:2017 covers evaluation of measurement uncertainty? Is the requirement the same for testing and calibration laboratories?

Q02: Under which clause does ISO/IEC 17025:2017 address metrological traceability? What does the standard require regarding the traceability chain?

Q03: Nonconforming work is addressed in which clause? What immediate actions must a laboratory take?

Q04: Which clause governs the review of requests, tenders, and contracts? What must a laboratory confirm before accepting work?

Q05: What is the distinction between method validation and method verification under Clause 7.2? When is each required?
[/USER]

=======================================================================
CONDITION B BATCH — With condensed skill context
=======================================================================
Batch [BATCH_N] of 6 | Questions [Q_START]–[Q_END]
Estimated input tokens: ~950

[SYSTEM]
You are a laboratory accreditation consultant. You have access to verified domain knowledge below. Use it to answer each question accurately in 2-4 sentences. Use the format: Q[number]: <answer>
[/SYSTEM]

[DOMAIN KNOWLEDGE]
Standard: ISO/IEC 17025:2017 (replaced 2005 edition). Aligned to Annex SL.

CLAUSE MAP:
4.1=Impartiality | 5.3=Range of activities | 6.2=Personnel competence (authorize+record+monitor) |
6.5=Traceability (unbroken chain to SI, stated uncertainty each link; ILAC P-10:2020) |
7.1=Contract review | 7.2=Methods (verification=standard; validation=non-standard/lab-developed) |
7.4=Item handling (unique ID, condition record, appropriate storage) |
7.6=Uncertainty (always for calibration; for testing when relevant) |
7.7.1=Internal QC (CRMs, replicates, blind samples) | 7.7.2=External PT (ISO/IEC 17043) |
7.8=Reports (title, lab ID, report ID, customer, item ID, dates, method, results+units+U, signatory, scope statement) |
7.9=Complaints | 7.10=Nonconforming work (suspend, evaluate, recall/retain, notify customer, authorize resumption, trigger 8.7) |
8.1=Option A: own system | Option B: ISO 9001 replaces 8.2–8.9 ONLY; Clauses 4–7 unchanged |
8.7=Corrective actions | 8.8=Internal audits (auditor independent; findings→corrective action→mgt review) |
8.9=Management review (planned intervals—no fixed frequency; inputs: audits, PT, feedback, NCRs)

UNCERTAINTY:
GUM = JCGM 100:2008 (publisher: JCGM) | Type A=statistical | Type B=certificate/spec/resolution
u_c(y)=sqrt(Σ[c_i·u(x_i)]²) where c_i=∂f/∂x_i | u=U/k | k=2→~95.45% | k=1.96→95.00%
ILAC P-14:07/2019 = policy on uncertainty in calibration certificates (must state U, k, confidence)

PT (ISO/IEC 17043): |z|≤2 satisfactory | 2<|z|<3 questionable | |z|≥3 unsatisfactory
En=(x_A−x_B)/sqrt(U_A²+U_B²) | |En|≤1.0 = equivalent

DOCUMENTS:
JCGM 100:2008=GUM | JCGM 200:2012=VIM | ILAC P-10:2020=traceability | ILAC P-14:07/2019=uncertainty in certs
ISO/IEC 17043=PT | ISO 5725=trueness (bias) + precision (std dev) — both required in method validation
[/DOMAIN KNOWLEDGE]

[USER]
[QUESTIONS — paste 5 questions here]
[/USER]

---

EXAMPLE BATCH 1 (Q01–Q05):

[SYSTEM]
You are a laboratory accreditation consultant. You have access to verified domain knowledge below. Use it to answer each question accurately in 2-4 sentences. Use the format: Q[number]: <answer>
[/SYSTEM]

[DOMAIN KNOWLEDGE]
Standard: ISO/IEC 17025:2017 (replaced 2005 edition). Aligned to Annex SL.

CLAUSE MAP:
4.1=Impartiality | 5.3=Range of activities | 6.2=Personnel competence (authorize+record+monitor) |
6.5=Traceability (unbroken chain to SI, stated uncertainty each link; ILAC P-10:2020) |
7.1=Contract review | 7.2=Methods (verification=standard; validation=non-standard/lab-developed) |
7.4=Item handling (unique ID, condition record, appropriate storage) |
7.6=Uncertainty (always for calibration; for testing when relevant) |
7.7.1=Internal QC (CRMs, replicates, blind samples) | 7.7.2=External PT (ISO/IEC 17043) |
7.8=Reports (title, lab ID, report ID, customer, item ID, dates, method, results+units+U, signatory, scope statement) |
7.9=Complaints | 7.10=Nonconforming work (suspend, evaluate, recall/retain, notify customer, authorize resumption, trigger 8.7) |
8.1=Option A: own system | Option B: ISO 9001 replaces 8.2–8.9 ONLY; Clauses 4–7 unchanged |
8.7=Corrective actions | 8.8=Internal audits (auditor independent; findings→corrective action→mgt review) |
8.9=Management review (planned intervals—no fixed frequency; inputs: audits, PT, feedback, NCRs)

UNCERTAINTY:
GUM = JCGM 100:2008 (publisher: JCGM) | Type A=statistical | Type B=certificate/spec/resolution
u_c(y)=sqrt(Σ[c_i·u(x_i)]²) where c_i=∂f/∂x_i | u=U/k | k=2→~95.45% | k=1.96→95.00%
ILAC P-14:07/2019 = policy on uncertainty in calibration certificates (must state U, k, confidence)

PT (ISO/IEC 17043): |z|≤2 satisfactory | 2<|z|<3 questionable | |z|≥3 unsatisfactory
En=(x_A−x_B)/sqrt(U_A²+U_B²) | |En|≤1.0 = equivalent

DOCUMENTS:
JCGM 100:2008=GUM | JCGM 200:2012=VIM | ILAC P-10:2020=traceability | ILAC P-14:07/2019=uncertainty in certs
ISO/IEC 17043=PT | ISO 5725=trueness (bias) + precision (std dev) — both required in method validation
[/DOMAIN KNOWLEDGE]

[USER]
Q01: Which clause of ISO/IEC 17025:2017 covers evaluation of measurement uncertainty? Is the requirement the same for testing and calibration laboratories?

Q02: Under which clause does ISO/IEC 17025:2017 address metrological traceability? What does the standard require regarding the traceability chain?

Q03: Nonconforming work is addressed in which clause? What immediate actions must a laboratory take?

Q04: Which clause governs the review of requests, tenders, and contracts? What must a laboratory confirm before accepting work?

Q05: What is the distinction between method validation and method verification under Clause 7.2? When is each required?
[/USER]

=======================================================================
BATCH SCHEDULE — 6 batches × 5 questions
=======================================================================

Batch 1: Q01–Q05  (Clause number traps: uncertainty, traceability, nonconforming, contracts, methods)
Batch 2: Q06–Q10  (Clause + numeric: internal QC, Option B, complaints, z-score, k-factor)
Batch 3: Q11–Q15  (Numeric: GUM formula, cert u calculation, En number, edition year, Type A/B)
Batch 4: Q16–Q21  (Concept: VIM traceability, accreditation scope, impartiality, trueness, competence, 5.3)
Batch 5: Q22–Q26  (Process: item handling, NCW recall, report elements, internal audit, mgt review)
Batch 6: Q27–Q30  (Document references: GUM, ILAC P-10, VIM, ILAC P-14)
