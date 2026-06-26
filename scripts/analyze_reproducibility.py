# -*- coding: utf-8 -*-
"""
analyze_reproducibility.py — turn repeat runs into the evidence Reviewer 3 asked for
("single run? why is temperature=0 sufficient?").

Reads scoring CSVs produced by run_grounding_benchmark.py (via repeat_runs.py), groups by
(model, condition, q_id) across the repeat tags, and reports TWO levels of reproducibility:

  1. Answer-level (token) determinism : are the raw answers identical across repeats?
  2. Score-level reproducibility       : does the graded 0-4 score change across repeats?
                                         (only counted where score_0_4 is filled in)
  3. Accuracy stability               : per-repeat total score -> mean +/- SD across repeats

The key R3 argument: even if some answers vary in wording (answer determinism < 100%),
if the SCORE is stable (score reproducibility ~100%, accuracy SD ~ 0) then the reported
accuracy figures are reproducible and a single run is sufficient.

Usage (stdlib only, runs anywhere):
    python analyze_reproducibility.py                       # all results/scoring_*.csv
    python analyze_reproducibility.py "results/scoring_*gemma*.csv"
    python analyze_reproducibility.py --label parallel1 "results/scoring_*rep*.csv"
"""
import os, sys, csv, glob, argparse, statistics
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_GLOB = os.path.join(HERE, "results", "scoring_*.csv")


def load_rows(pattern):
    rows = []
    for path in glob.glob(pattern):
        with open(path, encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if r.get("run_tag"):           # only repeat-tagged rows are comparable
                    rows.append(r)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pattern", nargs="?", default=DEFAULT_GLOB)
    ap.add_argument("--label", default="", help="optional label for this config (factorial study)")
    args = ap.parse_args()

    rows = load_rows(args.pattern)
    if not rows:
        print(f"No tagged rows matched: {args.pattern}"); return

    # group[(model, cond, qid)] = {run_tag: (answer, score_str)}
    group = defaultdict(dict)
    reps_by_model = defaultdict(set)
    for r in rows:
        key = (r["model"], r["condition"], r["q_id"])
        group[key][r["run_tag"]] = (r.get("answer", ""), r.get("score_0_4", "").strip())
        reps_by_model[r["model"]].add(r["run_tag"])

    models = sorted(reps_by_model)
    print(f"\n=== Reproducibility {('['+args.label+'] ') if args.label else ''}===")
    print(f"{'model':32}{'reps':>5}{'items':>7}{'ans-det%':>10}{'score-rep%':>12}{'acc mean±SD':>16}")

    summary = []
    for model in models:
        keys = [k for k in group if k[0] == model and len(group[k]) >= 2]
        if not keys:
            continue
        reps = sorted(reps_by_model[model])
        # answer-level determinism
        ans_stable = sum(1 for k in keys if len({group[k][t][0] for t in group[k]}) == 1)
        # score-level reproducibility (only where every rep has a score)
        scored = [k for k in keys if all(group[k][t][1] != "" for t in group[k])]
        score_stable = sum(1 for k in scored if len({group[k][t][1] for t in group[k]}) == 1)
        # per-repeat accuracy (sum of scores) -> mean/SD across reps
        rep_totals = []
        for t in reps:
            vals = [int(group[k][t][1]) for k in scored if t in group[k] and group[k][t][1].isdigit()]
            if vals:
                rep_totals.append(sum(vals))
        acc_txt = "-"
        if len(rep_totals) >= 2:
            acc_txt = f"{statistics.mean(rep_totals):.1f}±{statistics.pstdev(rep_totals):.2f}"
        elif rep_totals:
            acc_txt = f"{rep_totals[0]}"

        ans_pct = 100 * ans_stable / len(keys)
        score_pct = (100 * score_stable / len(scored)) if scored else float("nan")
        print(f"{model:32}{len(reps):>5}{len(keys):>7}{ans_pct:>9.1f}%"
              f"{(f'{score_pct:.1f}%' if scored else 'n/a'):>12}{acc_txt:>16}")
        summary.append((model, len(reps), len(keys), ans_pct, score_pct, acc_txt,
                        [k for k in keys if len({group[k][t][0] for t in group[k]}) != 1]))

    # list the items that varied (text) per model
    print("\n--- items whose ANSWER varied across repeats (candidate backend non-determinism) ---")
    for model, _, _, _, _, _, varied in summary:
        if varied:
            print(f"  {model}: {len(varied)} -> {[f'{c}/{q}' for _, c, q in varied][:12]}"
                  f"{' ...' if len(varied) > 12 else ''}")
        else:
            print(f"  {model}: none (fully deterministic)")

    print("\nInterpretation for Reviewer 3:")
    print("  * ans-det% = token-level reproducibility; score-rep% = does the 0-4 grade change.")
    print("  * If score-rep% ~ 100% and acc SD ~ 0 even when ans-det% < 100%, the reported")
    print("    accuracy is reproducible -> a single deterministic run is sufficient.")
    print("  * Run this under each backend config (Parallel 1 vs 4, CPU vs GPU offload) with")
    print("    --label to attribute any residual variance to the backend, not the method.")


if __name__ == "__main__":
    main()
