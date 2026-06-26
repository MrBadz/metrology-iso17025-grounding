# -*- coding: utf-8 -*-
"""
eval_c3_retrieval.py — OFFLINE before/after retrieval evaluation for the Study-1 C3 fix.

Measures *section-level hit* (does retrieval actually deliver the chunk that contains the
gold clause / required facts?) on the 30 grounding questions, WITHOUT needing LM Studio:
retrieval here is lexical (BM25 + clause-number boost), which is exactly the hybrid
component the fix proposes, so it is a fair proxy for "did the right section reach the model".

BEFORE = current H2 chunking over the ORIGINAL vault  (.preC3plus.bak where present), plain BM25
AFTER  = clause-aware chunking over the ENRICHED vault + BM25 + clause-boost

Run:  python3 eval_c3_retrieval.py
"""
import os, re, math, glob, collections
import grade_answers as ga   # reuse the gold clause/key regexes (unmodified)

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
# Source vault is not shipped (copyrighted standards + curated wiki); supply your own.
VAULT = os.path.join(os.environ.get("VAULT_DIR", os.path.join(_REPO, "vault")), "wiki")
QFILE = os.environ.get("PROMPT_B", os.path.join(_REPO, "benchmark", "prompts", "prompt_B_with_skill.md"))
SUBDIRS = ["sources", "concepts", "entities", "syntheses"]
TOKEN_BUDGET = 1143
CHARS_PER_TOKEN = 3.3
def atok(t): return int(len(t)/CHARS_PER_TOKEN)+1

CAT = {}
for q in range(1,9):   CAT[f"Q{q:02d}"]="clause"
for q in range(9,15):  CAT[f"Q{q:02d}"]="numeric"
for q in range(15,22): CAT[f"Q{q:02d}"]="concept"
for q in range(22,27): CAT[f"Q{q:02d}"]="process"
for q in range(27,31): CAT[f"Q{q:02d}"]="docref"

def strip_fm(md):
    if md.startswith("---"):
        e = md.find("\n---",3)
        if e!=-1: return md[e+4:]
    return md

# ---- chunkers ----
def chunk_h2(md, max_tokens=300):           # = current rag_common.chunk_wiki_md
    md=strip_fm(md); parts,cur=[],[]
    for line in md.splitlines():
        if line.startswith("## ") and cur: parts.append("\n".join(cur)); cur=[line]
        else: cur.append(line)
    if cur: parts.append("\n".join(cur))
    out=[]
    for p in parts:
        p=p.strip()
        if not p: continue
        if atok(p)<=max_tokens: out.append(p)
        else:
            w=p.split(); step=int(max_tokens*3)
            for i in range(0,len(w),step-40): out.append(" ".join(w[i:i+step]))
    return [c for c in out if c.strip()]

_CL = re.compile(r"(?:§|\bClause\s*|\bclause\s*|\bSection\s*|^\|\s*)(\d(?:\.\d{1,2}){0,3})\b", re.M)
def clauses_in(t): return sorted({m.group(1) for m in _CL.finditer(t or "")})

def chunk_clause(md, max_tokens=220, min_tokens=28):   # = rag_common.chunk_wiki_md_clause
    md=strip_fm(md); units=[]; h2=""; buf=[]
    def flush():
        if not buf: return
        body="\n".join(buf).strip()
        if body:
            head=f"{h2}\n" if (h2 and not body.startswith(h2)) else ""
            units.append((head+body).strip())
        buf.clear()
    for line in md.splitlines():
        if line.startswith("## "): flush(); h2=line; buf=[line]
        elif line.startswith("### "): flush(); buf=[line]
        elif re.match(r"^\s*[-*]\s+\*\*", line) or re.match(r"^\|\s*\d", line): flush(); buf=[line]
        else: buf.append(line)
    flush()
    merged,acc=[],""
    for u in units:
        acc=(acc+"\n"+u).strip() if acc else u
        if atok(acc)>=min_tokens: merged.append(acc); acc=""
    if acc:
        if merged: merged[-1]=merged[-1]+"\n"+acc
        else: merged.append(acc)
    out=[]
    for u in merged:
        if atok(u)<=max_tokens: out.append(u)
        else:
            hd=u.splitlines()[0] if u.startswith(("## ","### ")) else ""
            w=u.split(); step=int(max_tokens*3)
            for j,i in enumerate(range(0,len(w),step-30)):
                piece=(hd+"\n"+" ".join(w[i:i+step])).strip() if (hd and j>0) else " ".join(w[i:i+step])
                out.append(piece)
    return [c for c in out if c.strip()]

# ---- corpus ----
def wiki_files(original=False):
    files=[os.path.join(VAULT,"overview.md")]
    for d in SUBDIRS:
        files += sorted(glob.glob(os.path.join(VAULT,d,"*.md")))
    files=[f for f in files if os.path.isfile(f) and ".preC3plus.bak" not in f]
    real=[]
    for f in files:
        if original and os.path.exists(f+".preC3plus.bak"): real.append(f+".preC3plus.bak")
        else: real.append(f)
    return real

def build_corpus(chunker, original):
    chunks=[]
    for f in wiki_files(original):
        src=os.path.relpath(f, VAULT).replace(".preC3plus.bak","")
        md=open(f,encoding="utf-8",errors="ignore").read()
        for t in chunker(md):
            chunks.append({"text":t,"source":src,"clauses":clauses_in(t)})
    return chunks

# ---- BM25 ----
_TOK=re.compile(r"[a-z0-9]+(?:\.[a-z0-9]+)*")
def toks(s): return _TOK.findall(s.lower())

class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.docs=[toks(d) for d in docs]; self.k1=k1; self.b=b
        self.N=len(self.docs); self.dl=[len(d) for d in self.docs]
        self.avgdl=sum(self.dl)/max(1,self.N)
        df=collections.Counter()
        for d in self.docs:
            for w in set(d): df[w]+=1
        self.idf={w:math.log(1+(self.N-n+0.5)/(n+0.5)) for w,n in df.items()}
        self.tf=[collections.Counter(d) for d in self.docs]
    def scores(self, q):
        qt=toks(q); out=[0.0]*self.N
        for i in range(self.N):
            s=0.0; dl=self.dl[i]
            for w in qt:
                if w in self.tf[i]:
                    f=self.tf[i][w]; idf=self.idf.get(w,0.0)
                    s+=idf*f*(self.k1+1)/(f+self.k1*(1-self.b+self.b*dl/self.avgdl))
            out[i]=s
        return out

def query_clauses(q):
    return sorted({m.group(1) for m in re.finditer(r"(?:Clause|clause|Section|section|§)\s*(\d(?:\.\d{1,2}){0,3})", q)})

def retrieve(bm25, chunks, q, boost=False, budget=TOKEN_BUDGET, top_k=12):
    sc=bm25.scores(q)
    if boost:
        qcl=query_clauses(q)
        if qcl:
            mx=max(sc) or 1.0
            for i,c in enumerate(chunks):
                if any(cl in c["clauses"] for cl in qcl): sc[i]+=mx*1.5+2.0
    order=sorted(range(len(chunks)), key=lambda i:-sc[i])[:top_k]
    picked=[]; used=0
    for i in order:
        t=atok(chunks[i]["text"])
        if used+t>budget:
            if budget-used>=40: picked.append({**chunks[i],"trunc":True})
            break
        picked.append({**chunks[i],"trunc":False}); used+=t
    return picked

# ---- gold hit test ----
def section_hit(qid, picked):
    spec=ga.G[qid]
    text=" ".join(p["text"] for p in picked if not p["trunc"])
    if spec["kind"] in ("clause","doc_num"):
        return 1 if ga.has_any(text, spec["gold"]) else 0
    # concept/numeric: need >=60% of key facts available in retrieved text
    n=len(spec["key"]); 
    if not n: return ""
    frac=ga.count_hits(text.lower(), spec["key"])/n
    return 1 if frac>=0.6 else 0

# ---- run ----
def load_questions():
    txt=open(QFILE,encoding="utf-8").read(); user=txt.split("[USER]",1)[-1]
    return re.findall(r"^(Q\d{2}):\s*(.+)$", user, re.M)

def run(label, chunker, original, boost):
    chunks=build_corpus(chunker, original)
    bm=BM25([c["text"] for c in chunks])
    res={}
    for qid,qtext in load_questions():
        picked=retrieve(bm, chunks, qtext, boost=boost)
        res[qid]=section_hit(qid, picked)
    return label, len(chunks), res

if __name__=="__main__":
    before=run("BEFORE (H2 chunks, original vault, plain BM25)", chunk_h2, True, False)
    after =run("AFTER  (clause chunks, enriched vault, BM25+clause-boost)", chunk_clause, False, True)
    qs=[q for q,_ in load_questions()]
    print(f"\nwiki chunks: BEFORE={before[1]}  AFTER={after[1]}\n")
    print(f"{'Qid':4}{'cat':9}{'BEFORE':>8}{'AFTER':>7}   change")
    nb=na=0
    for q in qs:
        b=before[2][q]; a=after[2][q]
        nb+= (b==1); na+=(a==1)
        flag = "  FIXED" if (b==0 and a==1) else ("  lost" if (b==1 and a==0) else "")
        print(f"{q:4}{CAT[q]:9}{str(b):>8}{str(a):>7}{flag}")
    print(f"\nsection-hit: BEFORE {nb}/30 ({100*nb/30:.0f}%)   AFTER {na}/30 ({100*na/30:.0f}%)")
    print("\nby category (hits/total):")
    for cat in ["clause","numeric","concept","process","docref"]:
        qq=[q for q in qs if CAT[q]==cat]
        b=sum(before[2][q]==1 for q in qq); a=sum(after[2][q]==1 for q in qq)
        print(f"  {cat:9} BEFORE {b}/{len(qq)}   AFTER {a}/{len(qq)}")
