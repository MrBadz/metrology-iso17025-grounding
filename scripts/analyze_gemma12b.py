# -*- coding: utf-8 -*-
"""Non-destructive Study-1 analysis for gemma-4-12b-agentic-fable5 (grades in memory only)."""
import os, csv, json, glob, statistics as st
import grade_answers as ga

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
TAG = "gemma-4-12b-agentic-fable5"

CAT = {}
for q in range(1, 9):   CAT[f"Q{q:02d}"] = "clause"
for q in range(9, 15):  CAT[f"Q{q:02d}"] = "numeric"
for q in range(15, 22): CAT[f"Q{q:02d}"] = "concept"
for q in range(22, 27): CAT[f"Q{q:02d}"] = "process"
for q in range(27, 31): CAT[f"Q{q:02d}"] = "docref"

# the 4 main reps (C0-C3) and the 4 C2H reps -- use the populated (non-empty) batches
MAIN = sorted(glob.glob(os.path.join(RES, f"scoring_2026062*{TAG}*.csv")))
def load(path):
    jp = ga.jsonl_for(path)
    hits = {}
    if jp:
        for line in open(jp, encoding="utf-8"):
            if line.strip():
                r = json.loads(line); hits[(r["condition"], r["q_id"])] = r.get("hits", [])
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    return rows, hits

# collect: per (condition, rep) -> {qid: (score, answer, cf, hc, rhit)}
data = {}          # (cond, repkey) -> {qid: dict}
for path in MAIN:
    rows, hits = load(path)
    if not rows: continue
    repkey = os.path.basename(path).split("_")[1] + os.path.basename(path).split("_")[2]
    for r in rows:
        qid = r["q_id"]
        if qid not in ga.G: continue
        s, why = ga.grade(qid, r.get("answer", ""))
        cf, hc = ga.cite_signals(qid, r.get("cited_docs",""), r.get("cited_clauses",""), r.get("retrieved_sources",""))
        cond = r["condition"]
        is_rag = cond in ("C2","C2H","C3","C4")
        rhit = ""
        if is_rag:
            rhit = ga.retrieval_hit(qid, hits.get((cond, qid), []))
        data.setdefault((cond, repkey), {})[qid] = dict(score=s, ans=r.get("answer",""),
            cf=cf, hc=(hc if is_rag else ""), rhit=rhit)

# ----- mean score per condition (avg over reps & questions) -----
print("=== MEAN SCORE /4 PER CONDITION (avg over reps) ===")
conds = ["C0","C1","C2","C2H","C3"]
reps_by_cond = {}
for (cond, rep) in data: reps_by_cond.setdefault(cond, []).append(rep)
cond_means = {}
for c in conds:
    reps = sorted(set(reps_by_cond.get(c, [])))
    per_rep = []
    for rep in reps:
        sc = [v["score"] for v in data[(c,rep)].values()]
        per_rep.append(sum(sc)/len(sc))
    if per_rep:
        cond_means[c] = sum(per_rep)/len(per_rep)
        print(f"  {c:5} mean={cond_means[c]:.2f}/4  total≈{cond_means[c]*30:.1f}/120  (reps={len(reps)}, per-rep={['%.2f'%x for x in per_rep]})")

# ----- per category x condition (avg over reps) -----
print("\n=== MEAN SCORE /4 BY CATEGORY x CONDITION ===")
cats = ["clause","numeric","concept","process","docref"]
print(f"{'category':10}" + "".join(f"{c:>7}" for c in conds))
for cat in cats:
    line = f"{cat:10}"
    for c in conds:
        reps = sorted(set(reps_by_cond.get(c, [])))
        vals = []
        for rep in reps:
            sc = [v["score"] for q,v in data[(c,rep)].items() if CAT[q]==cat]
            if sc: vals.append(sum(sc)/len(sc))
        line += f"{(sum(vals)/len(vals) if vals else 0):>7.2f}"
    print(line)

# ----- retrieval & citation (RAG conds) -----
print("\n=== RETRIEVAL & CITATION (RAG conditions, avg over reps) ===")
for c in ["C2","C2H","C3"]:
    reps = sorted(set(reps_by_cond.get(c, [])))
    if not reps: continue
    hitr, hallur, faith = [], [], []
    for rep in reps:
        vs = list(data[(c,rep)].values())
        h = [v["rhit"] for v in vs if v["rhit"]!=""]
        hc = [v["hc"] for v in vs if v["hc"]!=""]
        cf = [v["cf"] for v in vs if v["cf"]!=""]
        if h: hitr.append(sum(bool(x) for x in h)/len(h))
        if hc: hallur.append(sum(bool(x) for x in hc)/len(hc))
        if cf: faith.append(sum(bool(x) for x in cf)/len(cf))
    def pct(a): return f"{100*sum(a)/len(a):.0f}%" if a else "n/a"
    print(f"  {c:5} retrieval-hit={pct(hitr)}  hallucinated-citation={pct(hallur)}  cite-faithful={pct(faith)}")

# ----- reproducibility across reps (C0-C3 main batch) -----
print("\n=== REPRODUCIBILITY ACROSS 4 REPS (C0,C1,C2,C3) ===")
mainconds = ["C0","C1","C2","C3"]
# answers identical across reps?
ans_det, score_rep = [], []
acc_per_rep = {}
allreps = sorted(set(r for c in mainconds for r in reps_by_cond.get(c,[])))
for rep in allreps:
    tot = 0
    for c in mainconds:
        if (c,rep) in data:
            tot += sum(v["score"] for v in data[(c,rep)].values())
    acc_per_rep[rep] = tot
# per question: distinct answers / scores across reps
for c in mainconds:
    reps = sorted(set(reps_by_cond.get(c,[])))
    if len(reps) < 2: continue
    for qid in ga.G:
        anss = [data[(c,rep)][qid]["ans"] for rep in reps if qid in data[(c,rep)]]
        scs  = [data[(c,rep)][qid]["score"] for rep in reps if qid in data[(c,rep)]]
        if len(anss) == len(reps):
            ans_det.append(1 if len(set(anss))==1 else 0)
            score_rep.append(1 if len(set(scs))==1 else 0)
accv = list(acc_per_rep.values())
print(f"  ans-det%  (identical text across reps): {100*sum(ans_det)/len(ans_det):.1f}%")
print(f"  score-rep% (identical 0-4 across reps): {100*sum(score_rep)/len(score_rep):.1f}%")
print(f"  acc per rep (sum /480 over C0-C3): {accv}  mean={st.mean(accv):.1f}  SD={st.pstdev(accv):.2f}")
