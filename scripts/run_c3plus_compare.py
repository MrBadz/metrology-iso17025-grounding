# -*- coding: utf-8 -*-
"""
run_c3plus_compare.py — fair before/after for the Study-1 C3 grounding fix.

Runs a set of conditions at ONE shared token budget (parity) on the machine where
LM Studio is up, grades them with the deterministic rubric, and prints a per-question +
per-condition table. Default compares C3 (old wiki RAG) vs C3P (clause-aware + clause-boost),
but pass --conditions to include C2/C2H so every RAG condition is measured at the same budget.

  # tuned C3P at a higher budget, kept EQUAL to C2/C2H (parity), under n_ctx=4096:
  python run_c3plus_compare.py --model <id> --conditions C2 C2H C3 C3P --budget 2800 --clause-boost 0.15

Notes:
- The --budget flag is applied uniformly to all RAG conditions, so the comparison stays fair.
- Rebuild index_wiki_clause first only if the vault changed: build_index.py --wiki-clause
"""
import os, csv, glob, subprocess, argparse, sys
HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")

CAT = {}
for q in range(1, 9):   CAT[f"Q{q:02d}"] = "clause"
for q in range(9, 15):  CAT[f"Q{q:02d}"] = "numeric"
for q in range(15, 22): CAT[f"Q{q:02d}"] = "concept"
for q in range(22, 27): CAT[f"Q{q:02d}"] = "process"
for q in range(27, 31): CAT[f"Q{q:02d}"] = "docref"


def sh(cmd):
    print("›", " ".join(str(c) for c in cmd)); subprocess.run(cmd, check=True)


def newest(pattern):
    fs = sorted(glob.glob(os.path.join(RES, pattern)), key=os.path.getmtime)
    return fs[-1] if fs else None


def scores(path):
    out = {}
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        if r.get("score_0_4", "") != "":
            out[(r["condition"], r["q_id"])] = int(r["score_0_4"])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--budget", type=int, default=2800,
                    help="shared token budget for ALL RAG conditions (parity). Keep total < n_ctx=4096.")
    ap.add_argument("--clause-boost", type=float, default=0.15, help="C3P clause-match bonus (cosine scale)")
    ap.add_argument("--conditions", nargs="+", default=["C3", "C3P"])
    ap.add_argument("--rebuild-index", action="store_true", help="rebuild index_wiki_clause first")
    ap.add_argument("--reps", type=int, default=1)
    a = ap.parse_args()
    py = sys.executable

    if a.rebuild_index:
        sh([py, "build_index.py", "--wiki-clause"])

    allsc = {c: {} for c in a.conditions}
    for rep in range(1, a.reps + 1):
        sh([py, "run_grounding_benchmark.py", "--model", a.model,
            "--conditions", *a.conditions, "--budget", str(a.budget),
            "--clause-boost", str(a.clause_boost), "--tag", f"c3cmp_b{a.budget}_rep{rep}"])
        sc_csv = newest(f"scoring_*c3cmp_b{a.budget}_rep{rep}*.csv")
        sh([py, "grade_answers.py"])
        for (cond, qid), v in scores(sc_csv).items():
            if cond in allsc:
                allsc[cond][qid] = v

    qs = [f"Q{i:02d}" for i in range(1, 31)]
    print(f"\n========  budget={a.budget}  clause_boost={a.clause_boost}  ========")
    head = "Qid  cat      " + "".join(f"{c:>6}" for c in a.conditions)
    print(head)
    for q in qs:
        print(f"{q}  {CAT[q]:8}" + "".join(f"{str(allsc[c].get(q,'')):>6}" for c in a.conditions))
    print("\nMEAN /4   " + "   ".join(
        f"{c}={sum(allsc[c].values())/len(allsc[c]):.2f}" for c in a.conditions if allsc[c]))
    print("TOTAL/120 " + "   ".join(
        f"{c}={sum(allsc[c].values())}" for c in a.conditions if allsc[c]))


if __name__ == "__main__":
    main()
