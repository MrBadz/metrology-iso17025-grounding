# -*- coding: utf-8 -*-
"""
rag_common.py — shared config + helpers for Study 1 (IMSA 9893) grounding benchmark.
Runs on the user's Windows machine against LM Studio at 127.0.0.1:1234.

Install once:  pip install requests numpy pypdf python-docx
"""
import os, re, json, glob, time
import numpy as np
import requests

# ========================== CONFIG (edit if needed) ==========================
LM_STUDIO   = "http://127.0.0.1:1234/v1"      # LM Studio Local Server (OpenAI-compatible)
CHAT_MODEL  = "gemma-4-e2b-it-ud"             # default chat model id (override per run with --model)
EMBED_MODEL = "text-embedding-bge-m3"          # exact embedding id LM Studio reports (used by all runs)
#  -> run  `python build_index.py --check`  to print the exact model IDs LM Studio reports

HERE      = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)

# Source-document vault for RAG (C2/C2H/C3). NOT shipped — it contains copyrighted
# standards PDFs + a curated wiki. Supply your own and point to it with the VAULT_DIR
# env var, or drop it at <repo>/vault/. See scripts/README.md -> "Source documents".
VAULT    = os.environ.get("VAULT_DIR", os.path.join(REPO_ROOT, "vault"))
RAW_DIR  = os.path.join(VAULT, "raw")
WIKI_DIR = os.path.join(VAULT, "wiki")

# These ship in the repo. Override with env vars if you relocate them.
SKILL_DIR = os.environ.get("SKILL_DIR", os.path.join(REPO_ROOT, "skill"))
PROMPT_B  = os.environ.get(
    "PROMPT_B", os.path.join(REPO_ROOT, "benchmark", "prompts", "prompt_B_with_skill.md"))

INDEX_DIR = os.path.join(HERE, "index")
OUT_DIR   = os.path.join(HERE, "results")

TOKEN_BUDGET   = 900     # Study 1 hard cap on injected grounding (keeps total prompt well under n_ctx=4096)
CHARS_PER_TOKEN = 3.3    # conservative estimate (Thai tokenizes to more tokens/char; better to over-count)
ANSWER_MAX_TOKENS = 768  # room for reasoning models (DeepSeek-R1) to finish <think> AND the answer;
                          # non-reasoning models still stop at EOS well before this, so outputs are unchanged
SEED  = 0                # fixed sampling seed (no effect under temp=0 greedy, but rules sampling OUT as a cause)
TOP_P = 1.0              # no nucleus filtering (control)
TOP_K = 1                # force greedy explicitly regardless of temperature (ignored by backends that don't support it)
# ============================================================================

os.makedirs(INDEX_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)


def approx_tokens(text: str) -> int:
    """Conservative token estimate for mixed Thai/English text."""
    return int(len(text) / CHARS_PER_TOKEN) + 1


def truncate_to_tokens(text: str, budget: int) -> str:
    max_chars = int(budget * CHARS_PER_TOKEN)
    return text if len(text) <= max_chars else text[:max_chars].rsplit(" ", 1)[0]


# ----------------------------- LM Studio API --------------------------------
def list_models():
    r = requests.get(f"{LM_STUDIO}/models", timeout=30)
    r.raise_for_status()
    return [m["id"] for m in r.json().get("data", [])]


def embed(texts, model=EMBED_MODEL, batch=16, warmup=True):
    """Return np.ndarray (n, dim). Accepts str or list[str]."""
    if isinstance(texts, str):
        texts = [texts]
    if warmup:  # guard against cold-start empty (AI_WORK_SUMMARY 7.1)
        try:
            requests.post(f"{LM_STUDIO}/embeddings",
                          json={"model": model, "input": "warmup"}, timeout=120)
        except Exception:
            pass
    out = []
    for i in range(0, len(texts), batch):
        chunk = texts[i:i + batch]
        r = requests.post(f"{LM_STUDIO}/embeddings",
                          json={"model": model, "input": chunk}, timeout=300)
        r.raise_for_status()
        data = sorted(r.json()["data"], key=lambda d: d["index"])
        out.extend(d["embedding"] for d in data)
    v = np.asarray(out, dtype=np.float32)
    v /= (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9)   # L2-normalize for cosine
    return v


def chat(system: str, user: str, model=CHAT_MODEL, temperature=0.0, max_tokens=ANSWER_MAX_TOKENS,
         seed=SEED, top_p=TOP_P, top_k=TOP_K, return_reasoning=False):
    """Return the assistant content (str). If return_reasoning=True, return
    (content, reasoning, finish_reason). `reasoning` is taken from the LM Studio / OpenAI
    `reasoning_content` (or `reasoning`) field for reasoning models, falling back to an inline
    <think>...</think> block in the content. finish_reason='length' flags a generation that
    ran out of budget (a truncated chain-of-thought)."""
    r = requests.post(f"{LM_STUDIO}/chat/completions", json={
        "model": model,
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": user}],
        "temperature": temperature,
        "max_tokens": max_tokens,
        "seed": seed,
        "top_p": top_p,
        "top_k": top_k,
    }, timeout=600)
    r.raise_for_status()
    choice = r.json()["choices"][0]
    msg = choice.get("message", {})
    content = (msg.get("content") or "").strip()
    if not return_reasoning:
        return content
    reasoning = (msg.get("reasoning_content") or msg.get("reasoning") or "").strip()
    if not reasoning:                                   # fall back to inline <think> tags
        m = re.search(r"<think>(.*?)</think>", content, re.S | re.I)
        if m:
            reasoning = m.group(1).strip()
        elif "<think>" in content.lower():              # unclosed/truncated reasoning
            reasoning = re.split(r"<think>", content, flags=re.I)[-1].strip()
    return content, reasoning, choice.get("finish_reason", "")


# ----------------------------- Text extraction ------------------------------
def read_text_file(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext in (".md", ".txt"):
            return open(path, encoding="utf-8", errors="ignore").read()
        if ext == ".pdf":
            from pypdf import PdfReader
            return "\n".join((pg.extract_text() or "") for pg in PdfReader(path).pages)
        if ext == ".docx":
            import docx
            return "\n".join(p.text for p in docx.Document(path).paragraphs)
    except Exception as e:
        print(f"  ! skip {os.path.basename(path)}: {e}")
    return ""


def strip_frontmatter(md: str) -> str:
    if md.startswith("---"):
        end = md.find("\n---", 3)
        if end != -1:
            return md[end + 4:]
    return md


# ----------------------------- Chunking -------------------------------------
def chunk_by_words(text, size=200, overlap=50):
    words, chunks, i = text.split(), [], 0
    while i < len(words):
        chunks.append(" ".join(words[i:i + size]))
        i += size - overlap
    return [c for c in chunks if c.strip()]


STANDARD_RX = re.compile(r"ISO|IEC|ILAC|JCGM|OIML|EA-|17025|17043|9001|5725|GUM|VIM", re.I)
_CLAUSE_ANCHOR = re.compile(r"(?<![.\d])(\d(?:\.\d{1,2}){0,2})\s+(?=[A-Z])")


def is_standard(filename):
    """Clause-structured standards benefit from heading-aware chunking; prose books do not."""
    return bool(STANDARD_RX.search(filename))


def chunk_raw_by_clause(text, max_tokens=300, min_tokens=60):
    """Heading-aware chunking for clause-structured standards (PDF text is flattened, so we
    split on clause-number anchors like '7.6 ', '7.8.6 ' and keep the clause id + title at the
    head of each chunk). Removes dotted-leader TOC entries first. Returns None if the document
    has too few clause anchors (caller falls back to chunk_by_words)."""
    t = re.sub(r"[^.]{0,90}?\.{3,}\s*\d*", " ", text)   # drop whole TOC entries: "Title .... 13"
    t = re.sub(r"\s{2,}", " ", t).strip()
    anchors = [m.start() for m in _CLAUSE_ANCHOR.finditer(t)]
    if len(anchors) < 8:
        return None
    anchors = [0] + [a for a in anchors if a > 0]
    segs = [t[a:(anchors[i + 1] if i + 1 < len(anchors) else len(t))].strip()
            for i, a in enumerate(anchors)]
    segs = [x for x in segs if x]
    out, buf = [], ""
    for x in segs:                                   # glue tiny heading fragments to their body
        buf = (buf + " " + x).strip() if buf else x
        if approx_tokens(buf) >= min_tokens:
            out.append(buf); buf = ""
    if buf:
        out.append(buf)
    final = []
    for x in out:                                    # split overlong, keeping clause id prefix
        if approx_tokens(x) <= max_tokens:
            final.append(x); continue
        head = re.match(r"\d(?:\.\d{1,2}){0,2}", x)
        pref = (head.group(0) + " ") if head else ""
        w = x.split(); step = int(max_tokens * 3)
        for j in range(0, len(w), step):
            final.append((pref if j > 0 else "") + " ".join(w[j:j + step]))
    return [c for c in final if c.strip()]


def chunk_wiki_md(md, max_tokens=300):
    """Split a wiki markdown page by H2 sections; further split overlong sections."""
    md = strip_frontmatter(md)
    parts, cur = [], []
    for line in md.splitlines():
        if line.startswith("## ") and cur:
            parts.append("\n".join(cur)); cur = [line]
        else:
            cur.append(line)
    if cur:
        parts.append("\n".join(cur))
    out = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if approx_tokens(p) <= max_tokens:
            out.append(p)
        else:
            out.extend(chunk_by_words(p, size=int(max_tokens * 3), overlap=40))
    return out


# Clause-number mentions inside wiki prose: "§7.6", "Clause 6.2", "7.7.2", or a leading
# table-cell number "| 7 |". Used both to split finer and to tag chunks for clause-boosting.
_WIKI_CLAUSE_RX = re.compile(
    r"(?:§|\bClause\s*|\bclause\s*|\bSection\s*|^\|\s*)(\d(?:\.\d{1,2}){0,3})\b", re.M)


def clauses_in(text):
    """Sorted unique clause-number tokens mentioned in a wiki chunk/heading (for boost metadata)."""
    return sorted({m.group(1) for m in _WIKI_CLAUSE_RX.finditer(text or "")})


def chunk_wiki_md_clause(md, max_tokens=220, min_tokens=28):
    """Finer, clause-aware wiki chunker (Study-1 C3+ retrieval fix).

    Problem it solves: chunk_wiki_md() cuts only at H2, so a single section like
    '## Key Points' bundles many separate clause statements (§4.1, §6.5, §7.2, §7.7.2 ...)
    into one chunk. A clause-specific question then either (a) fails to rank that fat chunk
    in the top-k, or (b) gets it truncated, so the one relevant sentence never reaches the
    model -> refusal. Splitting at H3 / bullet / table-row level makes each clause statement
    its own retrievable unit, and keeps the H2 heading + any clause id as a prefix so the
    unit is still self-describing.

    Returns list[(text, clauses)] where clauses = clause-number tokens for boost metadata.
    """
    md = strip_frontmatter(md)
    units, h2 = [], ""
    buf = []

    def flush():
        if not buf:
            return
        body = "\n".join(buf).strip()
        if body:
            head = f"{h2}\n" if (h2 and not body.startswith(h2)) else ""
            units.append((head + body).strip())
        buf.clear()

    for line in md.splitlines():
        if line.startswith("## "):
            flush(); h2 = line; buf = [line]
        elif line.startswith("### "):
            flush(); buf = [line]
        elif re.match(r"^\s*[-*]\s+\*\*", line) or re.match(r"^\|\s*\d", line):
            # a bulleted clause statement or a clause table row starts a new atomic unit
            flush(); buf = [line]
        else:
            buf.append(line)
    flush()

    # glue tiny fragments forward to reach min_tokens; split overlong by words (keep heading)
    merged, acc = [], ""
    for u in units:
        acc = (acc + "\n" + u).strip() if acc else u
        if approx_tokens(acc) >= min_tokens:
            merged.append(acc); acc = ""
    if acc:
        if merged:
            merged[-1] = merged[-1] + "\n" + acc
        else:
            merged.append(acc)

    out = []
    for u in merged:
        if approx_tokens(u) <= max_tokens:
            out.append((u, clauses_in(u)))
        else:
            hd = u.splitlines()[0] if u.startswith(("## ", "### ")) else ""
            for j, c in enumerate(chunk_by_words(u, size=int(max_tokens * 3), overlap=30)):
                piece = (hd + "\n" + c).strip() if (hd and j > 0) else c
                out.append((piece, clauses_in(piece)))
    return [(t, cl) for t, cl in out if t.strip()]


# ----------------------------- Index IO -------------------------------------
def save_index(name, vectors, metas):
    np.savez_compressed(os.path.join(INDEX_DIR, f"{name}.npz"), vectors=vectors)
    with open(os.path.join(INDEX_DIR, f"{name}.jsonl"), "w", encoding="utf-8") as f:
        for m in metas:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")


def load_index(name):
    vectors = np.load(os.path.join(INDEX_DIR, f"{name}.npz"))["vectors"]
    metas = [json.loads(l) for l in open(os.path.join(INDEX_DIR, f"{name}.jsonl"), encoding="utf-8")]
    return vectors, metas


# ----------------------------- Benchmark inputs -----------------------------
def load_skill_block():
    """The exact ~900-token DOMAIN KNOWLEDGE block injected as the paper's Condition B (= C1)."""
    txt = open(PROMPT_B, encoding="utf-8").read()
    m = re.search(r"\[DOMAIN KNOWLEDGE\](.*?)\[/DOMAIN KNOWLEDGE\]", txt, re.S)
    return m.group(1).strip() if m else ""


def load_questions():
    """Parse Q01..Q30 from the [USER] block of prompt_B_with_skill.md -> [(id, text), ...]."""
    txt = open(PROMPT_B, encoding="utf-8").read()
    user = txt.split("[USER]", 1)[-1]
    qs = re.findall(r"^(Q\d{2}):\s*(.+)$", user, re.M)
    return [(qid, qtext.strip()) for qid, qtext in qs]


# ----------------------------- Citation extraction --------------------------
# Detect documents/standards the answer claims to use, and the clause/section it points to.
_DOC_PATTERNS = [
    r"ISO/IEC\s?\d{3,5}(?:[-‑]\d+)?(?::\d{4})?",        # ISO/IEC 17025:2017, ISO/IEC 17043
    r"ISO\s?\d{1,5}(?:[-‑]\d+)?(?::\d{4})?",            # ISO 9001:2015, ISO 5725-1, ISO 1:2016
    r"(?<!ISO/)IEC\s?\d{3,5}(?::\d{4})?",                   # standalone IEC only (not the IEC of ISO/IEC)
    r"JCGM\s?\d{2,3}(?::\d{4})?",                            # JCGM 100:2008, JCGM 200:2012
    r"ILAC\s?[PG][-‑]?\d{1,2}(?::\d{2}/\d{4}|:\d{4})?", # ILAC P-10:2020, ILAC P-14:07/2019, ILAC G8
    r"EA[-‑]?\d/\d{2}",                                 # EA-4/02
    r"OIML\s?[A-Z]\s?\d+",                                   # OIML D 10
    r"\bGUM\b", r"\bVIM\b", r"\bAnnex\s?SL\b",
]
_CLAUSE_RE = re.compile(r"(?:Clause|clause|Section|section|§)\s*(\d+(?:\.\d+){0,3})")
_ANNEX_RE = re.compile(r"\bAnnex\s+([A-Z]{1,2})\b")


def _dedupe(seq):
    seen, out = set(), []
    for x in seq:
        k = re.sub(r"\s+", " ", x).strip()
        if k and k.lower() not in seen:
            seen.add(k.lower()); out.append(k)
    return out


def strip_reasoning(text):
    """Remove <think>...</think> chains (DeepSeek-R1 style) so grading/citation use the FINAL answer.
    If reasoning is truncated (unclosed <think>), keep what remains as a fallback."""
    t = re.sub(r"<think>.*?</think>", "", text, flags=re.S | re.I).strip()
    if "<think>" in t.lower():                      # truncated/unclosed reasoning
        t = re.split(r"<think>", t, flags=re.I)[0].strip()
    return t if t else text.strip()


def extract_citations(text):
    """Return {'docs': [...], 'clauses': [...]} found in an answer string."""
    docs = []
    for pat in _DOC_PATTERNS:
        docs += re.findall(pat, text)
    clauses = _CLAUSE_RE.findall(text)
    clauses += [f"Annex {a}" for a in _ANNEX_RE.findall(text) if a != "SL"]
    return {"docs": _dedupe(docs), "clauses": _dedupe(clauses)}

# (C3+ retrieval fix: clause-aware wiki chunker chunk_wiki_md_clause + clauses_in helper above)
