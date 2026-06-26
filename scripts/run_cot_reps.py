# -*- coding: utf-8 -*-
"""
run_cot_reps.py — run several reasoning-captured repeats of DeepSeek-R1 in ONE command,
to confirm the chain-of-thought "override" pattern is stable across repeats (Reviewer 3, C3).

Each repeat calls run_grounding_benchmark.py with --capture-reasoning, tagged cotrep<i>
(the tag contains "cot", so these runs are excluded from the main statistics). The first
reasoning run you already did (tag "cot") counts as rep 1, so the default here runs reps 2-4.

Usage (defaults shown):
    python run_cot_reps.py
    python run_cot_reps.py --start 2 --count 3 --model deepseek-r1-distill-qwen-7b --max-tokens 2500
    python run_cot_reps.py --start 1 --count 4        # if you want a fresh full set cotrep1..4
"""
import os, sys, subprocess, argparse, time

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="deepseek-r1-distill-qwen-7b")
    ap.add_argument("--conditions", nargs="+", default=["C0", "C1", "C2", "C2H", "C3"])
    ap.add_argument("--start", type=int, default=2, help="first rep number (default 2; the 'cot' run is rep 1)")
    ap.add_argument("--count", type=int, default=3, help="how many reps to run (default 3 -> cotrep2,3,4)")
    ap.add_argument("--max-tokens", type=int, default=2500, help="output budget so the CoT is not truncated")
    args = ap.parse_args()

    reps = list(range(args.start, args.start + args.count))
    print(f"Model: {args.model} | reps: cotrep{reps[0]}..cotrep{reps[-1]} "
          f"| conditions: {args.conditions} | max_tokens: {args.max_tokens}\n")
    for n, i in enumerate(reps, 1):
        tag = f"cotrep{i}"
        print(f"\n############## {args.model}  {tag}  ({n}/{len(reps)}) ##############")
        cmd = [sys.executable, os.path.join(HERE, "run_grounding_benchmark.py"),
               "--model", args.model, "--tag", tag, "--conditions", *args.conditions,
               "--capture-reasoning", "--max-tokens", str(args.max_tokens)]
        t0 = time.time()
        rc = subprocess.run(cmd, cwd=HERE).returncode
        print(f"  -> {tag} finished in {time.time()-t0:.0f}s (exit {rc})")
        if rc != 0:
            print(f"  ! {tag} returned non-zero; continuing to the next rep.")
    print("\nAll reasoning-capture reps done. Tell Claude, then run:")
    print('    python analyze_cot.py "results/run_*deepseek*cot*.jsonl"')


if __name__ == "__main__":
    main()
