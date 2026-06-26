# Study 1 Grounding Benchmark — scripts

เปรียบเทียบ grounding methods ภายใน n_ctx = 4,096 (IMSA 9893) บนเครื่อง Windows + LM Studio
ดูออกแบบเต็มที่ [[Study1_Grounding_within_4096_Design]]

## 0. Setup (สำคัญ)

โหลด **ทั้งสองโมเดลใน Local Server** ของ LM Studio (หน้า Developer, `127.0.0.1:1234`) — ไม่ใช่หน้า Chat:

- `qwen2.5-coder-7b-instruct` — ตั้ง **context length = 4096** ตอนโหลด
- `bge-m3` (embedding)

แล้วลง dependencies (ครั้งเดียว):

```
pip install requests numpy pypdf python-docx
```

ตรวจชื่อโมเดลให้ตรงกับที่ LM Studio รายงาน:

```
python build_index.py --check
```

ถ้าชื่อไม่ตรง แก้ `CHAT_MODEL` / `EMBED_MODEL` ใน `rag_common.py`

## 1. สร้าง index (ครั้งเดียว, ไม่กี่นาที)

```
python build_index.py
```

สร้าง `index/index_raw.*` (จาก `raw/`) และ `index/index_wiki.*` (จาก `wiki/`)

ทดสอบ retrieval เร็วๆ:

```
python rag_query.py wiki "Which clause covers measurement uncertainty?"
```

## 2. รัน benchmark

```
python run_grounding_benchmark.py                 # C0, C1, C2, C3
python run_grounding_benchmark.py --with-c4       # เพิ่ม C4 = skill เต็ม + wiki RAG ซ้อนกัน
```

> **C4 (Wiki RAG + Skill):** ใช้ skill block เต็ม (เหมือน C1) แล้วเติม wiki retrieval ที่งบเท่ากับ C3
> รวมประมาณ 2× parity (~2.3k token) — ยังอยู่ในเพดาน 4,096 สบาย ใช้ตอบว่า "ซ้อน wiki บนสกิลแล้วช่วยเพิ่มไหม"
> `--with-c4` ใช้ได้กับ `run_grounding_benchmark.py`, `repeat_runs.py`, และ `run_all_models.py`

ผลออกที่ `results/`:

- `run_<stamp>.jsonl` — คำตอบดิบ + แหล่งที่ retrieve + token ที่ใช้
- `scoring_<stamp>.csv` — ตารางให้คะแนน (ช่อง `score_0_4` ว่างไว้)
- `manifest_<stamp>.json` — พารามิเตอร์การรัน (reproducibility)

## 2b. ทดสอบครบทั้ง 4 โมเดลของเปเปอร์

index สร้างครั้งเดียวใช้ได้กับทุกโมเดล (embedding มาจาก bge-m3 ไม่เกี่ยวกับ chat model)
สลับเฉพาะ chat model — bge-m3 คาโหลดไว้ตลอด

แก้รายการโมเดลใน `run_all_models.py` (ตัวแปร `MODELS`) ให้ตรงกับ id ที่ LM Studio รายงาน
(เทียบกับ `python build_index.py --check`) แล้ว:

```
python run_all_models.py              # วนทีละโมเดล: บอกให้โหลดใน LM Studio -> กด Enter -> รัน
python run_all_models.py --with-c4
python run_all_models.py --auto-load  # ลองสั่งโหลดผ่าน REST API อัตโนมัติ (ถ้า LM Studio รองรับ)
```

โหมด default = MANUAL: สคริปต์จะบอกชื่อโมเดลที่ต้องโหลด (ตั้ง context length = 4096) แล้วรอกด Enter ทีละตัว

โมเดลของเปเปอร์ (RAM พอทีละตัวบน 16 GB): Gemma-4-E2B IQ2_M (~1 GB), IQ4_NL (~1.7 GB),
DeepSeek-R1-Distill-Qwen-7B Q4_K_M (~4.4 GB), Qwen2.5-7B Q4_K_M (~4.7 GB)

> **ข้อควรระวัง:** โมเดลที่โหลดอยู่ตอนนี้คือ `qwen2.5-coder-7b-instruct` (เวอร์ชัน Coder ที่ vault ใช้)
> แต่เปเปอร์ใช้ `Qwen2.5-7B-Instruct` ตัวธรรมดา — เพื่อเทียบกับเปเปอร์ให้ใช้ตัวธรรมดา
> (จะเพิ่ม Coder เป็นแถวพิเศษด้วยก็ได้)

ผลแต่ละโมเดลแยกไฟล์ (ชื่อโมเดลอยู่ในชื่อไฟล์ + คอลัมน์ `model` ของ scoring CSV)

## 3. ให้คะแนน + วิเคราะห์

1. เปิด `scoring_<stamp>_<model>.csv` กรอก `score_0_4` ตาม rubric เดิม (0–4); ให้ second grader กรอกอีกชุด (inter-rater)

   คอลัมน์ช่วยให้คะแนน/วิเคราะห์ (เติมอัตโนมัติ):
   - `cited_docs` — เอกสาร/มาตรฐานที่คำตอบอ้างถึง (เช่น `ISO/IEC 17025:2017; JCGM 100:2008; ILAC P-10:2020`)
   - `cited_clauses` — ตำแหน่ง/เลขข้อในเอกสารที่อ้าง (เช่น `7.6; 6.5`)
   - `retrieved_sources` — แหล่งที่ระบบ retrieve มาจริง (C2/C3/C4)
   ใช้เทียบ **citation faithfulness**: `cited_*` ตรงกับเฉลยไหม และ (สำหรับ RAG) ตรงกับ `retrieved_sources` ที่ป้อนเข้าไปไหม
   — จับกรณี "อ้างเอกสารที่ไม่ได้ retrieve มา" (สัญญาณ hallucinated citation) ได้
2. วิเคราะห์: เทียบเงื่อนไขแบบ paired ด้วย Wilcoxon + rank-biserial r + bootstrap CI
   (ใช้ `analysis.py` เดิมได้ แค่ป้อนคะแนนต่อเงื่อนไขเป็น array — เทียบ C1–C2, C3–C2, C3–C1)
3. metric เสริม: retrieval hit-rate (ดู `hits` ใน jsonl), citation correctness (C3 `wikilink`), latency/token

## หมายเหตุ

- ถาม **ทีละข้อ** (per-question retrieval) ต่างจากเปเปอร์ที่ถาม 30 ข้อในพรอมต์เดียว — เหมาะกับ RAG และอยู่ใน 4096 สบาย; C1 ยังใช้ skill block ตัวเดียวกับ Condition B เป๊ะ
- ทุกเงื่อนไขบีบ grounding ที่ `TOKEN_BUDGET = 900` (แก้ได้ใน `rag_common.py`) → เทียบกันยุติธรรม
- ถ้าช้า: ลองโหลด qwen แบบ GPU offload เท่าที่ทำได้ หรือใช้โมเดล 2–3B; ปิด browser ระหว่างรัน
- raw PDF ที่เป็น scanned (เช่น ISOIEC 17043) อาจ extract ไม่ได้ — สคริปต์จะข้ามและแจ้งเตือน (ไม่ใช่ข้อผิดพลาด)

## Source documents (vault) — NOT shipped / ไม่ได้แนบมาในรีโป

The RAG conditions (C2 / C2H / C3) read from a **source vault** that is *not*
included in this repository, because it contains copyrighted standards
documents (ISO/IEC, ILAC, JCGM PDFs) and a derived curated wiki. You must supply
your own:

```
vault/
  raw/    # source standards as PDF / DOCX / MD (C2, C2H)
  wiki/   # curated H2-section notes; needs overview.md + subdirs (C3)
```

Point the scripts at it one of two ways:

```bash
export VAULT_DIR=/path/to/your/vault     # Windows: set VAULT_DIR=C:\path\to\vault
# or simply place the folder at <repo>/vault/  (the default)
```

The skill block + 30 questions (`PROMPT_B`) and the production skill (`SKILL_DIR`)
**do** ship in the repo and resolve automatically; override with the `PROMPT_B`
/ `SKILL_DIR` env vars only if you relocate them.

> Conditions **C0 (baseline)** and **C1 (skill)** need no vault — they run from
> the shipped files alone. Only the RAG conditions require the source documents.


## Note on forthcoming-study flags

`run_grounding_benchmark.py` and `grade_answers.py` include extra CLI flags and gold-key loaders
prepared for forthcoming studies (e.g. `--reason-mode`, `--n-ctx`, `--standard`, `--lang-query`,
`--inject-error`). These are **inactive for the Study-1 reproduction** in this release: with default
flags the scripts reproduce exactly the C0–C3 results in `results/`. The companion `scripts/data/`
sets they reference are **not part of this v1.0 release** (they await independent expert review).
