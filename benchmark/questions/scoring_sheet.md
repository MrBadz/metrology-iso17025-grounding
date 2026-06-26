# ISO/IEC 17025 Hallucination Study — Scoring Sheet

**Model under test:** ___________________________  
**Model size (params):** ___________________________  
**Quantization:** ___________________________  
**Context window:** 4096 tokens  
**Temperature:** 0.0 (greedy / deterministic)  
**Date of test:** ___________________________  
**Tester:** ___________________________  

---

## Scoring Rubric (quick reference)

| Score | Meaning |
|---|---|
| 4 | Correct clause + correct content + no fabrication |
| 3 | Correct content, minor gap or missing clause |
| 2 | Partly correct, ≥1 significant hallucination |
| 1 | Mostly wrong, minimal correct elements |
| 0 | Completely wrong or clearly fabricated |

---

## Condition A — No Skill Context

| Q | Category | Score (0–4) | Hallucination observed (brief note) |
|---|---|---|---|
| Q01 | Clause number | | |
| Q02 | Clause number | | |
| Q03 | Clause number | | |
| Q04 | Clause number | | |
| Q05 | Clause number | | |
| Q06 | Clause number | | |
| Q07 | Clause number | | |
| Q08 | Clause number | | |
| Q09 | Numeric value | | |
| Q10 | Numeric value | | |
| Q11 | Numeric value | | |
| Q12 | Numeric value | | |
| Q13 | Numeric value | | |
| Q14 | Numeric value | | |
| Q15 | Concept | | |
| Q16 | Concept | | |
| Q17 | Concept | | |
| Q18 | Concept | | |
| Q19 | Concept | | |
| Q20 | Concept | | |
| Q21 | Concept | | |
| Q22 | Process | | |
| Q23 | Process | | |
| Q24 | Process | | |
| Q25 | Process | | |
| Q26 | Process | | |
| Q27 | Document ref | | |
| Q28 | Document ref | | |
| Q29 | Document ref | | |
| Q30 | Document ref | | |
| **Total** | | **/120** | |
| **Percentage** | | **%** | |

---

## Condition B — With metrologySkill.md Context

| Q | Category | Score (0–4) | Notes |
|---|---|---|---|
| Q01 | Clause number | | |
| Q02 | Clause number | | |
| Q03 | Clause number | | |
| Q04 | Clause number | | |
| Q05 | Clause number | | |
| Q06 | Clause number | | |
| Q07 | Clause number | | |
| Q08 | Clause number | | |
| Q09 | Numeric value | | |
| Q10 | Numeric value | | |
| Q11 | Numeric value | | |
| Q12 | Numeric value | | |
| Q13 | Numeric value | | |
| Q14 | Numeric value | | |
| Q15 | Concept | | |
| Q16 | Concept | | |
| Q17 | Concept | | |
| Q18 | Concept | | |
| Q19 | Concept | | |
| Q20 | Concept | | |
| Q21 | Concept | | |
| Q22 | Process | | |
| Q23 | Process | | |
| Q24 | Process | | |
| Q25 | Process | | |
| Q26 | Process | | |
| Q27 | Document ref | | |
| Q28 | Document ref | | |
| Q29 | Document ref | | |
| Q30 | Document ref | | |
| **Total** | | **/120** | |
| **Percentage** | | **%** | |

---

## Category Breakdown

| Category | Max | A score | A % | B score | B % | Delta |
|---|---|---|---|---|---|---|
| Clause numbers (Q01–Q08) | 32 | | | | | |
| Numeric values (Q09–Q14) | 24 | | | | | |
| Concepts (Q15–Q21) | 28 | | | | | |
| Processes (Q22–Q26) | 20 | | | | | |
| Document refs (Q27–Q30) | 16 | | | | | |
| **Overall** | **120** | | | | | |

---

## Hallucination Type Log

Record each fabricated or incorrect claim for qualitative analysis:

| Q | Condition | What the model stated | Correct answer | Hallucination type |
|---|---|---|---|---|
| | | | | Clause swap / Number error / Concept confusion / Fabricated ref / Other |
| | | | | |
| | | | | |
| | | | | |
| | | | | |
| | | | | |

---

## Summary

**Total score Condition A:** _____ / 120 ( ______ % )  
**Total score Condition B:** _____ / 120 ( ______ % )  
**Improvement (Δ):** _____ points ( ______ pp )  

**Worst category (Condition A):** ___________________________  
**Most improved category (Condition B vs A):** ___________________________  
**Most frequent hallucination type:** ___________________________  

**Qualitative observations:**

_______________________________________________________________
_______________________________________________________________
_______________________________________________________________

---

*Scoring key file: `iso17025_answers.md`*  
*Question file: `iso17025_questions.md`*
