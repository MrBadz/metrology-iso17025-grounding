# -*- coding: utf-8 -*-
"""
repeat_runs.py — run run_grounding_benchmark.py N times for ONE model to check repeatability.

Each repeat is tagged rep1..repN; output files include the model name and the repeat tag:
    results/run_<stamp>_<model>_rep<i>.jsonl
    results/scoring_<stamp>_<model>_rep<i>.csv
After all repeats it compares the runs and reports how many answers are identical
(at temperature = 0.0 they should be 100% identical -> a determinism check for the paper).

Usage:
    python repeat_runs.py --model gemma-4-e2b-it-ud
    python repeat_runs.py --model qwen2.5-7b-instruct --repeats 4 --with-c4
    python repeat_runs.py --model deepseek-r1-distill-qwen-7b --conditions C0 C1 C3
"""
import os, sys, glob, csv, json, time, subprocess, argparse
from collections import defaultdict
import rag_common as rc


def safe(name):
    return "".join(c if c.isalnum() else "-" for c in name)


def newest(pattern):
    files = glob.glob(os.path.join(rc.OUT_DIR, pattern))
    return max(files, key=os.path.getmtime) if files else None


def load_answers(jsonl_path):
    d = {}
    for line in open(jsonl_path, encoding="utf-8"):
        r = json.loads(line)
        d[(r["condition"], r["q_id"])] = r["answer"]
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=rc.CHAT_MODEL, help="chat model id (must be loaded in LM Studio)")
    ap.add_argument("--repeats", type=int, default=4)
    ap.add_argument("--conditions", nargs="+", default=["C0", "C1", "C2", "C3"])
    ap.add_argument("--with-c4", action="store_true")
    ap.add_argument("--budget", type=int, default=0,
                    help="override RAG grounding token budget (e.g. 1500). Tag gets a _b<budget> suffix.")
    ap.add_argument("--capture-reasoning", action="store_true", help="record chain-of-thought (reasoning models)")
    ap.add_argument("--max-tokens", type=int, default=0, help="output budget (e.g. 2500 for CoT capture)")
    args = ap.parse_args()

    sm = safe(args.model)
    print(f"Model: {args.model}  |  repeats: {args.repeats}  |  conditions: {args.conditions}")

    bsuf = f"_b{args.budget}" if args.budget else ""
    rep_files = []
    for i in range(1, args.repeats + 1):
        tag = f"rep{i}{bsuf}"
        print(f"\n############## {args.model}  {tag}  ({i}/{args.repeats}) ##############")
        cmd = [sys.executable, "run_grounding_benchmark.py",
               "--model", args.model, "--tag", tag, "--conditions", *args.conditions]
        if args.with_c4:
            cmd.append("--with-c4")
        if args.budget:
            cmd += ["--budget", str(args.budget)]
        if args.capture_reasoning:
            cmd.append("--capture-reasoning")
        if args.max_tokens:
            cmd += ["--max-tokens", str(args.max_tokens)]
        subprocess.run(cmd, check=False)
        f = newest(f"run_*_{sm}_{tag}.jsonl")
        rep_files.append((tag, f))
        print(f"  -> {os.path.basename(f) if f else 'NOT FOUND'}")

    # ---------- repeatability comparison ----------
    runs = [(tag, load_answers(f)) for tag, f in rep_files if f]
    if len(runs) < 2:
        print("\nNot enough completed runs to compare."); return
    keys = sorted(set().union(*[set(d) for _, d in runs]))
    base_tag, base = runs[0]

    print(f"\n================ Repeatability vs {base_tag} ================")
    for tag, d in runs[1:]:
        same = sum(1 for k in keys if d.get(k) == base.get(k))
        print(f"  {tag}: {same}/{len(keys)} identical answers ({100*same/len(keys):.1f}%)")

    # per-item distinct-answer count across all repeats
    distinct = {k: len({d.get(k) for _, d in runs}) for k in keys}
    n_stable = sum(1 for k in keys if distinct[k] == 1)
    print(f"\n  Fully stable items (identical across all {len(runs)} runs): {n_stable}/{len(keys)}")
    if n_stable == len(keys):
        print("  => deterministic at temperature=0.0 (expected). ")
    else:
        varying = [k for k in keys if distinct[k] > 1]
        print(f"  => {len(varying)} items varied: {varying[:10]}{' ...' if len(varying)>10 else ''}")

    # write a wide comparison CSV
    stamp = time.strftime("%Y%m%d_%H%M%S")
    out = os.path.join(rc.OUT_DIR, f"repeatability_{stamp}_{sm}.csv")
    with open(out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["model", "condition", "q_id"] + [t for t, _ in runs] + ["n_distinct"])
        for (cond, qid) in keys:
            w.writerow([args.model, cond, qid] + [d.get((cond, qid), "") for _, d in runs] + [distinct[(cond, qid)]])
    print(f"\nComparison CSV: {out}")


if __name__ == "__main__":
    main()
