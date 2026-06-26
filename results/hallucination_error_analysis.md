# Hallucination & Error Analysis — per-question (C0/C1/C2/C2H/C3)

_4 models x 4 repeated runs (480 answers per condition; 2,400 total). Scores = Form-1 0-4 rubric. Error type assigned deterministically from the grader signals (cited reference vs gold, key-fact coverage, hallucination markers, refusal)._

**Error taxonomy.** `correct` (score 4) · `partial` (some key facts, 0-0.6 coverage) · `minor` (mostly right, not full) · `missing_ref` (no clause/doc cited, none correct) · `wrong_ref` (cited a clause/document that is incorrect) · `content_halluc` (a fabricated/ reversed fact flagged) · `refusal` (declares it lacks the information).

## 1. Error profile by condition (% of 480 answers)

| Type | C0 | C1 | C2 | C2H | C3 |
|---|---|---|---|---|---|
| correct | 40% | 80% | 61% | 67% | 48% |
| partial | 28% | 10% | 15% | 16% | 17% |
| minor | 6% | 3% | 12% | 9% | 13% |
| missing_ref | 0% | 1% | 1% | 3% | 2% |
| wrong_ref | 19% | 4% | 7% | 1% | 9% |
| content_halluc | 1% | 2% | 0% | 1% | 6% |
| refusal | 7% | 0% | 3% | 3% | 6% |

**Confidently-wrong vs honest-fail** (the key hallucination contrast):

| | C0 | C1 | C2 | C2H | C3 |
|---|---|---|---|---|---|
| confidently-wrong (wrong_ref + content_halluc) | 20% | 6% | 8% | 2% | 14% |
| honest-fail (refusal + missing_ref) | 7% | 1% | 5% | 5% | 8% |

**Reading:** the baseline (C0) fabricates a clause/document reference 19% of the time; skill injection (C1) cuts confidently-wrong from 20% to 6%. **Heading-aware RAG (C2H) is the safest grounding — only 2% confidently-wrong** (it rarely cites a wrong clause). **Wiki RAG (C3) is the riskiest grounding — 14% confidently-wrong**, second only to the ungrounded baseline, because it retrieves plausible-but-wrong sections that the model then states with confidence.

## 2. Error profile by model (% of that model's 600 answers, C0-C3+C2H)

| Model | correct | partial | minor | missing_ref | wrong_ref | content_halluc | refusal |
|---|---|---|---|---|---|---|---|
| DeepSeek-R1 | 58% | 19% | 8% | 2% | 10% | 2% | 0% |
| Gemma-it | 56% | 18% | 9% | 4% | 5% | 2% | 6% |
| Gemma-UD(IQ2) | 52% | 19% | 10% | 0% | 10% | 2% | 7% |
| Qwen2.5 | 70% | 12% | 7% | 0% | 7% | 2% | 1% |

**Reading:** Qwen2.5 is strongest (70% correct). DeepSeek-R1 **never abstains (0% refusal) but asserts a wrong reference 10% of the time** — its chain-of-thought produces confident wrong citations. Gemma-it abstains most (6% refusal) — a more honest failure mode. The heavily-quantized Gemma-UD (IQ2) is weakest (52% correct, 10% wrong_ref).

## 3. Per-question scores and dominant error (mean Form-1 /4, pooled over 4 models x 4 reps)

| Q | cat | gold | C0 | C1 | C2 | C2H | C3 | dominant error (worst grounded cond) |
|---|---|---|---|---|---|---|---|---|
| Q28 | docref | ILAC P-10:2020 | 1.25 | 4 | 0.25 | 0.31 | 4 | C2: refusal |
| Q03 | clause | 7.10 | 0.25 | 3.81 | 2.75 | 3 | 0.31 | C3: wrong_ref |
| Q13 | numeric | En=(xA-xB)/sqrt(UA^2+UB^2), <=1 | 2 | 3.75 | 3 | 3.38 | 1.06 | C3: refusal |
| Q06 | clause | 7.7.1 | 2.44 | 3.81 | 2 | 3 | 2.12 | C2: minor |
| Q08 | clause | 7.9 | 1.56 | 3.88 | 2 | 3.88 | 2.12 | C2: wrong_ref |
| Q09 | numeric | z:2/3; ISO/IEC 17043 | 1.94 | 2.75 | 3.19 | 3.31 | 2.5 | C3: partial |
| Q29 | docref | JCGM 200:2012 | 1.25 | 3.38 | 2.25 | 3.69 | 3.12 | C2: partial |
| Q30 | docref | ILAC P-14:07/2019 | 1.06 | 4 | 3.5 | 3.25 | 2.25 | C3: content_halluc |
| Q17 | concept | scope set by AB | 3.31 | 2.88 | 3.75 | 2 | 3.38 | C2H: minor |
| Q10 | numeric | k=2 -> 95.45% | 2.12 | 3.56 | 3.38 | 3.06 | 3.5 | C2H: minor |
| Q14 | numeric | 2017 (repl 2005) | 2.75 | 4 | 3.25 | 3.5 | 2.19 | C3: content_halluc |
| Q12 | numeric | u=U/k=0.025 | 2.69 | 3.38 | 3.38 | 3.25 | 3.06 | C3: minor |
| Q27 | docref | JCGM 100:2008 | 1.5 | 3.44 | 3.25 | 4 | 3.69 | C2: correct |
| Q25 | process | 8.8 audit indep | 2.88 | 3.88 | 3.25 | 3.38 | 2.62 | C3: partial |
| Q04 | clause | 7.1 | 2.62 | 3.88 | 3.75 | 3.5 | 2.56 | C3: wrong_ref |
| Q20 | concept | 6.2 competence | 3.25 | 3.81 | 3.75 | 3.69 | 2.06 | C3: partial |
| Q26 | process | 8.9 planned intervals | 3.25 | 3.31 | 3.56 | 3.56 | 3.06 | C3: partial |
| Q23 | process | 7.10 recall+notify | 4 | 4 | 3.12 | 3.5 | 2.38 | C3: correct |
| Q01 | clause | 7.6 | 2.75 | 3.62 | 3.25 | 3.75 | 4 | C2: wrong_ref |
| Q07 | clause | 8.1 | 3 | 3.5 | 3.69 | 4 | 3.62 | C3: correct |
| Q02 | clause | 6.5 | 2.75 | 4 | 3.38 | 4 | 3.75 | C2: correct |
| Q11 | numeric | u_c=sqrt(sum(c_i u_i)^2) | 3.94 | 4 | 3.62 | 3.75 | 3.5 | C3: minor |
| Q24 | process | 7.8 report | 4 | 3.62 | 4 | 4 | 3.19 | C3: partial |
| Q16 | concept | VIM chain (3 props) | 3.5 | 3.62 | 4 | 4 | 3.75 | C3: correct |
| Q22 | process | 7.4 unique ID | 4 | 4 | 4 | 3.75 | 3.12 | C3: correct |
| Q21 | concept | 5.3 range | 4 | 4 | 4 | 4 | 3.19 | C3: correct |
| Q05 | clause | 7.2 | 4 | 4 | 4 | 3.69 | 3.75 | C2H: correct |
| Q15 | concept | TypeA stat / TypeB other | 3.75 | 4 | 4 | 4 | 4 | C2: correct |
| Q19 | concept | trueness=bias/precision=SD | 4 | 4 | 4 | 3.81 | 4 | C2H: correct |
| Q18 | concept | 4.1 impartiality | 4 | 4 | 4 | 4 | 4 | C2: correct |

## 4. Hallucination case studies (what the models actually cite)

- **Q28 (ILAC P-10:2020).** Raw RAG (C2/C2H) retrieves ILAC-G24/OIML D-10 instead of P-10 and the models then refuse (score ~0.3); wiki RAG (C3) and the skill retrieve the correct P-10 note and answer correctly (score 4). A pure **retrieval miss** in the raw corpus, not a generation fault.

- **Q03 (Nonconforming work, Clause 7.10).** Wiki RAG (C3) retrieves a Clause-8 (management) chunk, so every model answers "Clause 8" (mean 0.31); skill and both raw-RAG variants reach 7.10. A **retrieval mis-routing** that the wiki layer introduces.

- **Q17 (Scope of accreditation).** Heading-aware chunking hurts here (Gemma-it drops from 3.3 to 0 in C2H): the clause-headed chunk anchors the model to a wrong clause (4.6) and strips the 'accreditation body defines scope' context. Heading-aware chunking is not universally safe.

- **Q06 (Internal QC, Clause 7.7.1).** Every condition cites the parent clause 7.7 but misses the 7.7.1 (internal) vs 7.7.2 (external PT) distinction — grounding cannot disambiguate a sub-clause the retrieved chunk does not separate.

- **Q13 (En number).** Numeric-formula questions resist retrieval: C3 cites ISO 17025/GUM but cannot supply the formula (score 1.06); the skill encodes it explicitly and wins.

## 5. When grounding makes it worse

Number of (model x question) cells where a grounded condition scores >0.5 **below** the no-context baseline:

| Condition | cells worse than C0 (of 120) |
|---|---|
| C2 | 14 |
| C2H | 10 |
| C3 | 25 |

Wiki RAG (C3) degrades the baseline most often (worst cases: Gemma-it Q20-Q23 process/concept clauses drop 3-4 points when wiki retrieves the wrong clause). Heading-aware raw RAG (C2H) regresses least — it is the most conservative grounding.

## 6. Key takeaways

1. **Grounding's primary benefit is eliminating fabricated references**, not adding content: C0's 19% wrong-reference rate falls to 4% (skill) and 1% (heading-aware RAG).

2. **Safety ranking of grounding (by confidently-wrong rate): C2H (2%) < C1 (6%) < C2 (8%) < C3 (14%) < C0 (20%).** Heading-aware raw RAG is the safest; the curated wiki layer is the riskiest grounding because it confidently mis-routes to adjacent clauses.

3. **Failure modes are model-specific:** DeepSeek-R1 asserts wrong references (overconfident CoT, never abstains); Gemma-it abstains (honest-fail); Qwen is most reliable.

4. **Residual hard cases are structural:** sub-clause distinctions (7.7.1 vs 7.7.2), numeric formulas (En number), and documents missing from the raw corpus (ILAC P-10) are not fixed by any single grounding method.
