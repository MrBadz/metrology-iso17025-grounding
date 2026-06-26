# -*- coding: utf-8 -*-
"""
rag_query.py — retrieve top-k chunks under a token budget (Study 1: budget <= 900).
Importable (used by run_grounding_benchmark.py) and runnable as a CLI for spot checks.

    python rag_query.py wiki "Which clause covers measurement uncertainty?"
    python rag_query.py raw  "What is ILAC P-10?"  --budget 900
"""
import sys, re, argparse, numpy as np
import rag_common as rc

_CACHE = {}

def _get_index(collection):
    if collection not in _CACHE:
        _CACHE[collection] = rc.load_index(collection)   # (vectors, metas)
    return _CACHE[collection]


def retrieve(question, collection="index_wiki", token_budget=rc.TOKEN_BUDGET, top_k=8):
    """Return (context_text, hits[]). Greedily packs the highest-cosine chunks until
    the running token estimate would exceed token_budget (hard cap = Study 1 rule)."""
    vectors, metas = _get_index(collection)
    qv = rc.embed(question, warmup=False)[0]
    sims = vectors @ qv
    order = np.argsort(-sims)[:top_k]

    picked, used = [], 0
    for idx in order:
        m = metas[int(idx)]
        t = rc.approx_tokens(m["text"])
        if used + t > token_budget:
            # try to fit a truncated tail of this chunk, then stop
            remaining = token_budget - used
            if remaining >= 40:
                frag = rc.truncate_to_tokens(m["text"], remaining)
                picked.append({**m, "text": frag, "score": float(sims[idx]), "truncated": True})
            break
        picked.append({**m, "score": float(sims[idx]), "truncated": False})
        used += t

    # assemble context with light source tags (citation + provenance)
    blocks = []
    for p in picked:
        tag = p.get("wikilink") or p["source"]
        blocks.append(f"[source: {tag}]\n{p['text']}")
    context = "\n\n".join(blocks)
    hits = [{"id": p["id"], "source": p["source"], "score": round(p["score"], 4),
             "truncated": p["truncated"], "wikilink": p.get("wikilink", "")} for p in picked]
    return context, hits


_QCLAUSE = re.compile(r"(?:Clause|clause|Section|section|§)\s*(\d(?:\.\d{1,2}){0,3})")


def retrieve_hybrid(question, collection="index_wiki_clause", token_budget=rc.TOKEN_BUDGET,
                    top_k=12, clause_boost=2.0):
    """C3+ retriever: dense cosine + a clause-number boost.

    When the question names a clause (e.g. 'Clause 6.2'), chunks whose stored `clauses`
    metadata contains that exact clause id get an additive bonus so the correct *section*
    surfaces in the top-k even when the dense embedding (bge-m3) misses the bare identifier.
    Falls back to pure-dense behaviour when the index has no clause metadata or the question
    names no clause. Same greedy budget packing as retrieve()."""
    import numpy as np
    vectors, metas = _get_index(collection)
    qv = rc.embed(question, warmup=False)[0]
    sims = (vectors @ qv).astype(float)
    qcl = set(_QCLAUSE.findall(question))
    if qcl and clause_boost:
        for i, m in enumerate(metas):
            if qcl & set(m.get("clauses", [])):
                sims[i] += clause_boost
    order = np.argsort(-sims)[:top_k]

    picked, used = [], 0
    for idx in order:
        m = metas[int(idx)]
        t = rc.approx_tokens(m["text"])
        if used + t > token_budget:
            remaining = token_budget - used
            if remaining >= 40:
                frag = rc.truncate_to_tokens(m["text"], remaining)
                picked.append({**m, "text": frag, "score": float(sims[idx]), "truncated": True})
            break
        picked.append({**m, "score": float(sims[idx]), "truncated": False})
        used += t

    blocks = [f"[source: {p.get('wikilink') or p['source']}]\n{p['text']}" for p in picked]
    hits = [{"id": p["id"], "source": p["source"], "score": round(p["score"], 4),
             "truncated": p["truncated"], "wikilink": p.get("wikilink", "")} for p in picked]
    return "\n\n".join(blocks), hits


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("which", choices=["raw", "wiki"])
    ap.add_argument("question")
    ap.add_argument("--budget", type=int, default=rc.TOKEN_BUDGET)
    a = ap.parse_args()
    coll = "index_raw" if a.which == "raw" else "index_wiki"
    ctx, hits = retrieve(a.question, coll, a.budget)
    print(f"--- {len(hits)} hits (~{rc.approx_tokens(ctx)} tokens) ---")
    for h in hits:
        print(f"  {h['score']:.3f}  {h['source']}{'  [trunc]' if h['truncated'] else ''}")
    print("\n--- assembled context ---\n" + ctx)
