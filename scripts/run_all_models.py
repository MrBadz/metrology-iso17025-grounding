# -*- coding: utf-8 -*-
"""
run_all_models.py — run the Study 1 grounding benchmark across the 4 paper models
(+ any others), one at a time, on the user's Windows machine.

The vector index is model-independent (embeddings come from bge-m3), so you build it
ONCE with build_index.py and reuse it for every chat model here.

Two modes:
  * MANUAL (default, robust): the script tells you which model to load in LM Studio,
    you load it (set context length = 4096), press Enter, it runs, then moves on.
  * AUTO (--auto-load): tries the LM Studio REST endpoint POST /api/v1/models/load.
    Endpoint shape varies by LM Studio version; if it fails, fall back to MANUAL.

Usage:
    python run_all_models.py
    python run_all_models.py --with-c4
    python run_all_models.py --auto-load
"""
import sys, time, subprocess, argparse, requests
import rag_common as rc

# Edit these to match the EXACT model IDs your LM Studio reports (`python build_index.py --check`).
# Mapping to the IMSA 9893 paper models:
MODELS = [
    "gemma-4-e2b-it-iq2_m",                     # Gemma-4-E2B  IQ2_M  (~1.0 GB)
    "gemma-4-e2b-it-iq4_nl",                    # Gemma-4-E2B  IQ4_NL (~1.7 GB)
    "deepseek-r1-distill-qwen-7b",              # DeepSeek-R1-Distill-Qwen-7B Q4_K_M (~4.4 GB)
    "qwen2.5-7b-instruct",                      # Qwen2.5-7B  Q4_K_M (~4.7 GB)
    # NOTE: the model currently loaded is "qwen2.5-coder-7b-instruct" (the CODER variant,
    # used by the vault). The paper used plain "Qwen2.5-7B-Instruct". For comparability with
    # the paper, test the plain Instruct model; you may also add the Coder one as an extra row.
]


def loaded_ids():
    try:
        return set(rc.list_models())
    except Exception:
        return set()


def try_auto_load(model_id):
    """Best-effort load via LM Studio REST API v1. Returns True on apparent success."""
    try:
        r = requests.post(f"{rc.LM_STUDIO.replace('/v1','')}/api/v1/models/load",
                          json={"model": model_id, "context_length": 4096}, timeout=300)
        return r.ok
    except Exception as e:
        print(f"  auto-load failed ({e}); will ask you to load manually")
        return False


def ensure_loaded(model_id, auto):
    if model_id in loaded_ids():
        return True
    if auto and try_auto_load(model_id):
        for _ in range(30):
            if model_id in loaded_ids():
                return True
            time.sleep(2)
    # manual fallback
    input(f"\n>>> Load '{model_id}' in LM Studio Local Server with context length = 4096 "
          f"(keep bge-m3 loaded too), then press Enter... ")
    if model_id not in loaded_ids():
        print(f"  WARNING: '{model_id}' still not reported by the server. "
              f"Check the exact id with `python build_index.py --check`.")
        return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--with-c4", action="store_true")
    ap.add_argument("--conditions", nargs="+", default=["C0", "C1", "C2", "C3"])
    ap.add_argument("--auto-load", action="store_true")
    ap.add_argument("--models", nargs="+", default=MODELS)
    args = ap.parse_args()

    print(f"Models to test ({len(args.models)}):")
    for m in args.models:
        print("  -", m)

    for model_id in args.models:
        print(f"\n================  {model_id}  ================")
        if not ensure_loaded(model_id, args.auto_load):
            print(f"  skipping {model_id}")
            continue
        cmd = [sys.executable, "run_grounding_benchmark.py", "--model", model_id,
               "--conditions", *args.conditions]
        if args.with_c4:
            cmd.append("--with-c4")
        print("  running:", " ".join(cmd))
        subprocess.run(cmd, check=False)

    print("\nAll models done. Per-model files are in results/ (model name is in each filename "
          "and in the 'model' column of the scoring CSVs).")
    print("Tip: concatenate the scoring CSVs, fill score_0_4, then compare conditions per model "
          "with Wilcoxon (reuse analysis.py).")


if __name__ == "__main__":
    main()
