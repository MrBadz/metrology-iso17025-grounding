# -*- coding: utf-8 -*-
"""
compute_kappa.py — inter-rater reliability between the human second grader and the
automated rubric grader (claude-rubric-v1) for Study 1.

Reads the filled grading workbook (the 'Grading' sheet, column score_0_4) and the hidden
key CSV (row_id -> auto_score), joins on row_id, and reports:
  * n graded, exact agreement %, within-+/-1 %
  * Cohen's kappa (unweighted), linear-weighted, quadratic-weighted kappa
  * 5x5 confusion matrix (human rows x auto cols)
  * a list of the largest disagreements (|diff| >= 2) for review

Usage:
    python compute_kappa.py [workbook.xlsx] [key.csv]
Defaults: ../Study1_SecondGrader.xlsx (or ./), results/second_grader_key_20260611.csv
"""
import os, sys, csv, glob
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))


def find_workbook(arg):
    if arg and os.path.exists(arg):
        return arg
    for c in ("Study1_SecondGrader.xlsx", os.path.join("..", "Study1_SecondGrader.xlsx"),
              os.path.join(HERE, "..", "Study1_SecondGrader.xlsx")):
        if os.path.exists(c):
            return c
    hits = glob.glob(os.path.join(HERE, "..", "*SecondGrader*.xlsx"))
    return hits[0] if hits else None


def load_human(path):
    from openpyxl import load_workbook
    wb = load_workbook(path, data_only=True)
    ws = wb["Grading"] if "Grading" in wb.sheetnames else wb.active
    header = [c.value for c in ws[1]]
    ri, si = header.index("row_id"), header.index("score_0_4")
    out = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        rid, sc = row[ri], row[si]
        if rid is None:
            continue
        if sc is None or str(sc).strip() == "":
            out[rid] = None
        else:
            out[rid] = int(float(sc))
    return out


def load_key(path):
    d = {}
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        d[r["row_id"]] = int(r["auto_score"])
    return d


def kappa(pairs, weight=None):
    """pairs = [(human, auto)]; weight in {None,'linear','quadratic'}."""
    cats = [0, 1, 2, 3, 4]
    n = len(pairs)
    idx = {c: i for i, c in enumerate(cats)}
    O = [[0.0] * 5 for _ in range(5)]
    for h, a in pairs:
        O[idx[h]][idx[a]] += 1.0 / n
    rmarg = [sum(O[i]) for i in range(5)]
    cmarg = [sum(O[i][j] for i in range(5)) for j in range(5)]
    if weight is None:
        po = sum(O[i][i] for i in range(5))
        pe = sum(rmarg[i] * cmarg[i] for i in range(5))
        return (po - pe) / (1 - pe) if pe < 1 else 1.0
    def d(i, j):
        return abs(cats[i] - cats[j]) if weight == "linear" else (cats[i] - cats[j]) ** 2
    Do = sum(d(i, j) * O[i][j] for i in range(5) for j in range(5))
    De = sum(d(i, j) * rmarg[i] * cmarg[j] for i in range(5) for j in range(5))
    return 1 - Do / De if De > 0 else 1.0


def main():
    wb = find_workbook(sys.argv[1] if len(sys.argv) > 1 else None)
    key_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "results", "second_grader_key_20260611.csv")
    if not wb:
        print("Could not find the filled workbook (Study1_SecondGrader.xlsx)."); return
    if not os.path.exists(key_path):
        print(f"Could not find key: {key_path}"); return
    human, auto = load_human(wb), load_key(key_path)

    pairs, ungraded, missing_key = [], 0, 0
    rows = []
    for rid, hs in human.items():
        if hs is None:
            ungraded += 1; continue
        if rid not in auto:
            missing_key += 1; continue
        pairs.append((hs, auto[rid])); rows.append((rid, hs, auto[rid]))
    n = len(pairs)
    print(f"Workbook : {wb}")
    print(f"Key      : {key_path}")
    print(f"Graded   : {n} / {len(human)}  (ungraded blank: {ungraded}; rows missing from key: {missing_key})")
    if n == 0:
        print("\nNo graded rows yet — fill score_0_4 in the Grading sheet, then re-run."); return

    exact = sum(1 for h, a in pairs if h == a) / n
    within1 = sum(1 for h, a in pairs if abs(h - a) <= 1) / n
    print(f"\nExact agreement   : {100*exact:.1f}%")
    print(f"Within +/-1 point : {100*within1:.1f}%")
    print(f"Cohen's kappa            : {kappa(pairs):.3f}")
    print(f"Linear-weighted kappa    : {kappa(pairs,'linear'):.3f}")
    print(f"Quadratic-weighted kappa : {kappa(pairs,'quadratic'):.3f}")
    print("  (Landis-Koch: <0 poor, 0-.20 slight, .21-.40 fair, .41-.60 moderate, .61-.80 substantial, .81-1 almost perfect)")

    print("\nConfusion matrix (rows = human, cols = automated):")
    cats = [0, 1, 2, 3, 4]
    cnt = Counter((h, a) for h, a in pairs)
    print("        auto:  " + "".join(f"{c:>5}" for c in cats) + "   total")
    for h in cats:
        rowc = [cnt.get((h, a), 0) for a in cats]
        print(f"  human {h}:    " + "".join(f"{x:>5}" for x in rowc) + f"   {sum(rowc):>5}")
    print("     total:    " + "".join(f"{sum(cnt.get((h,a),0) for h in cats):>5}" for a in cats))

    big = sorted([r for r in rows if abs(r[1]-r[2]) >= 2], key=lambda r: -abs(r[1]-r[2]))
    print(f"\nLargest disagreements (|human - auto| >= 2): {len(big)}")
    for rid, h, a in big[:20]:
        print(f"  {rid}: human={h} auto={a}")
    if mismatch := [r for r in rows if r[1] != r[2]]:
        print(f"\nAny disagreement: {len(mismatch)}/{n} items ({100*len(mismatch)/n:.0f}%).")


if __name__ == "__main__":
    main()
