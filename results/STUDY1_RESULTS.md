# Study 1 — ผลการให้คะแนนและการวิเคราะห์ (Grounding within 4,096 tokens)

> สรุปผลตามแนวทางใน `Study1_Grounding_within_4096_Design.md` §3–5 และ `README.md` §3
> คะแนนทั้งหมดให้โดย **rubric grader อัตโนมัติ** (`grade_answers.py`, `grader=claude-rubric-v1`)
> ใช้ rubric 0–4 + เฉลยจาก `claude question/iso17025_answers.md` — เป็น deterministic (รันซ้ำได้ผลเดิม)
> ตารางตัวเลขเต็มอยู่ใน `results/analysis_summary.md`

## สิ่งที่ทำ

1. **เติม `score_0_4`** ในไฟล์ `scoring_*.csv` ทั้ง 16 ไฟล์ (4 โมเดล × 4 repeats × 5 เงื่อนไข × 30 ข้อ = 2,400 แถว) — สำรองต้นฉบับเป็น `.bak`
2. เพิ่มคอลัมน์วิเคราะห์: `cite_faithful`, `hallu_citation`, `retrieval_hit`, `grade_reason`
3. สถิติ paired ต่อโมเดล (Wilcoxon + rank-biserial r + bootstrap 95% CI + Holm–Bonferroni)
4. metric เสริม: retrieval hit-rate, citation faithfulness, hallucinated-citation, token
5. reproducibility ข้าม 4 repeats (ตอบ Reviewer 3)

## คะแนนรวมต่อเงื่อนไข (เฉลี่ย /4, รวม /120)

| โมเดล | C0 baseline | C1 skill | C2 raw RAG | C3 wiki RAG | C4 wiki+skill |
|---|---|---|---|---|---|
| deepseek-r1-distill-qwen-7b | 3.04 | **3.57** | 3.26 | 3.08 | 3.51 |
| gemma-4-e2b-it | 2.83 | **3.76** | 3.23 | 2.70 | 3.74 |
| gemma-4-e2b-it-ud (IQ2) | 2.23 | **3.71** | 3.12 | 2.84 | 3.64 |
| qwen2.5-7b | 3.07 | **3.88** | 3.62 | 3.36 | 3.82 |

**ลำดับที่เห็นชัดทุกโมเดล:** C1 (skill) ≈ C4 (skill+wiki) > C2 (raw RAG) > C3 (wiki RAG) ≳ C0 (baseline)

## ผลทดสอบสมมติฐาน

- **H1 (C1 ≥ C2): ยืนยัน** — skill ชนะ raw RAG ที่งบ token เท่ากันทุกโมเดล (mean diff +0.26 ถึง +0.58);
  มีนัยสำคัญหลัง Holm ใน gemma-4-e2b-it (p=0.042). curation ตัด retrieval noise ได้จริง
- **H2 (C3 ≥ C2): ไม่เป็นไปตามคาด — กลับด้าน** — wiki RAG **แพ้** raw RAG ทุกโมเดล (mean diff −0.27 ถึง −0.53)
  สาเหตุหลักคือหมวด process/clause (ดูด้านล่าง) ที่ wiki chunk ตัดที่ระดับ H2 แล้วได้ context ที่ตรงน้อยกว่า PDF ดิบ
- **H3 (C3 ≥ C1): ตรงข้าม — C1 (skill) ชนะ C3 (wiki) ทุกโมเดล** (C3−C1 = −0.48 ถึง −1.06, r −0.59 ถึง −0.90)
  มีนัยสำคัญหลัง Holm ใน 3/4 โมเดล (gemma-4-e2b-it p=0.011, gemma-ud p=0.011, qwen p=0.016) — ยกเว้น deepseek (p=0.114, ns)
  skill block แบบ static ที่ curate ไว้ดีกว่าการ retrieve wiki ภายในเพดาน 900 token
- **H4 (doc-reference):** หมวด docref คือจุดที่ grounding ช่วยมากที่สุด — C0 ได้แค่ 1.27/4 (โมเดลแต่งเลขเอกสารมั่ว)
  ขึ้นเป็น C1=3.70, C3=3.27 เมื่อมี identifier ที่ถูกต้องป้อนเข้าไป

**C4 ไม่ได้ดีกว่า C1 อย่างมีนัยสำคัญ** (C4−C1 ≈ 0, p>0.5 ทุกโมเดล) — การเอา wiki ไปซ้อนบน skill แทบไม่เพิ่มอะไร
แต่ **C4 > C3 ทุกโมเดล** (เพราะ skill เป็นตัวพยุง; มีนัยสำคัญใน gemma ทั้งสองตัว p≈0.011–0.014). แปลว่า "skill คือพระเอก ไม่ใช่ retrieval"

## คะแนนตามหมวด (เฉลี่ยข้ามโมเดล)

| หมวด | C0 | C1 | C2 | C3 | C4 |
|---|---|---|---|---|---|
| clause number | 2.42 | 3.81 | 3.10 | 2.78 | 3.85 |
| numeric | 2.57 | 3.57 | 3.30 | 2.64 | 3.21 |
| concept | 3.69 | 3.76 | 3.93 | 3.48 | 3.86 |
| process | 3.62 | 3.76 | 3.59 | 2.88 | 3.95 |
| **docref** | **1.27** | 3.70 | 2.31 | 3.27 | 3.38 |

จุดที่ baseline พังที่สุด = docref (1.27) และ clause (2.42) — ตรงกับสมมติฐานเรื่อง hallucinated citation/clause
หมวด concept โมเดลทำได้ดีอยู่แล้วแม้ไม่มี grounding (C0=3.69) → grounding ช่วยน้อยในหมวดนี้

## Retrieval & citation (เฉพาะ RAG: C2/C3/C4)

- **Retrieval hit-rate:** C2 (raw) = 70%, **C3 (wiki) = 100%, C4 = 100%** ทุกโมเดล —
  wiki layer ดึง "เอกสารเฉลยที่ถูกต้อง" เจอครบ แต่ที่คะแนนสุดท้ายแพ้ C2 แปลว่าปัญหาอยู่ที่ **generation** ไม่ใช่ retrieval
  (โมเดลได้ chunk ที่ถูกมาแล้วแต่ใช้ไม่เต็มที่ภายใน 900 token) — นี่คือการแยก retrieval-miss vs generation-miss ที่ R2.2/R3.1 ขอ
- **Hallucinated-citation rate (อ้างเอกสารที่ไม่ได้ retrieve มา):** C2 = 38–47%, **C3 = 15–22%, C4 = 13–32%** —
  wiki RAG อ้างอิงซื่อสัตย์กว่า raw RAG อย่างชัดเจน (จุดแข็ง vault citation ที่ raw ทำไม่ได้)
- **Citation faithful (อ้าง clause/เอกสารตรงเฉลย):** สูงสุดที่ C1/C4 (90–100% ใน qwen, gemma)

## Reproducibility (ตอบ Reviewer 3: "ทำไม single run + temp=0 ถึงพอ")

| โมเดล | ans-det% (ข้อความตรงกัน) | score-rep% (คะแนนตรงกัน) | acc mean±SD (/600 ต่อ rep) |
|---|---|---|---|
| deepseek-r1-distill-qwen-7b | 2.7% | 70.0% | 493.8 ± 6.14 |
| gemma-4-e2b-it | 49.3% | 92.0% | 488.0 ± 1.22 |
| gemma-4-e2b-it-ud | 39.3% | 83.3% | 466.5 ± 2.69 |
| qwen2.5-7b | 24.0% | 89.3% | 532.5 ± 3.50 |

**ข้อสรุปสำหรับ R3:** แม้ข้อความคำตอบจะไม่นิ่ง (ans-det ต่ำ เพราะ backend ของ LM Studio ไม่ deterministic 100%)
แต่ **คะแนน 0–4 นิ่งมาก** (score-rep 83–92% ในโมเดล instruct) และ **SD ของ accuracy รวมเล็กมาก** (≈0.2–1.2% ของคะแนนเต็ม)
→ ตัวเลข accuracy ที่รายงาน **reproducible** การรันครั้งเดียวที่ temp=0 จึงเพียงพอ
(ข้อยกเว้น: DeepSeek-R1-distill เป็น reasoning model แปรปรวนกว่า — score-rep 70%, SD 6.14 — ควรหมายเหตุไว้)

## ข้อควรระวังของวิธีให้คะแนน

คะแนนมาจาก rubric grader อัตโนมัติ (keyword/regex จับ clause, เอกสาร, key fact, ตัวล่อ hallucination)
จุดแข็งคือ **reproducible + ไม่มี grader drift** เหมาะกับประเด็น R3 โดยตรง
แต่เป็น heuristic — ควรให้ **second human grader** กรอกอีกชุดในคอลัมน์ `grader` แยก แล้ววัด inter-rater (เช่น Cohen's κ / quadratic-weighted κ)
ก่อนนำตัวเลขไปลงเปเปอร์ คอลัมน์ `grade_reason` ช่วยให้ตรวจย้อนได้ว่าแต่ละคะแนนมาจาก signal อะไร

## ไฟล์ผลลัพธ์

- `scoring_*.csv` (16 ไฟล์) — เติมคะแนน + คอลัมน์วิเคราะห์แล้ว (`.bak` = ต้นฉบับ)
- `analysis_summary.md` — ตารางสถิติเต็ม (per-model contrasts, category, retrieval, reproducibility)
- `analysis_pairwise.csv` — ผล Wilcoxon/CI/Holm แบบ machine-readable
- `reproducibility_summary.txt` — output ดิบของ `analyze_reproducibility.py`
- สคริปต์: `grade_answers.py`, `analysis.py`
