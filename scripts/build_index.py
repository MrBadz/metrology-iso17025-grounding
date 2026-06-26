# -*- coding: utf-8 -*-
"""
build_index.py — build two vector indexes for Study 1:
    index_raw  : ~200-token chunks from the vault's raw/ source documents (PDF/DOCX/MD)
    index_wiki : H2-section chunks from the vault's curated wiki/ pages

Usage (on Windows, with LM Studio running and bge-m3 + qwen loaded in the Local Server):
    python build_index.py --check      # print the model IDs LM Studio reports, then exit
    python build_index.py              # build both indexes
    python build_index.py --only wiki  # build only one
"""
import os, sys, glob, argparse
import rag_common as rc


def build_raw(heading=False):
    """heading=False -> blind 200-word chunks (index_raw, the original).
       heading=True  -> clause/heading-aware chunks for standards (index_raw_h)."""
    index_name = "index_raw_h" if heading else "index_raw"
    metas, texts = [], []
    files = [f for f in glob.glob(os.path.join(rc.RAW_DIR, "*")) if os.path.isfile(f)]
    print(f"raw/: {len(files)} files  (chunker: {'heading-aware' if heading else 'words(200/50)'})")
    for path in files:
        text = rc.read_text_file(path)
        if not text.strip():
            continue
        base = os.path.basename(path)
        chunks, mode = None, "words"
        if heading and rc.is_standard(base):
            chunks = rc.chunk_raw_by_clause(text)
            mode = "clause" if chunks else "words"
        if chunks is None:
            chunks = rc.chunk_by_words(text, size=200, overlap=50)
        for j, ch in enumerate(chunks):
            texts.append(ch)
            metas.append({"id": f"{base}#{j}", "text": ch, "source": base, "path": path,
                          "kind": "raw", "chunker": mode, "heading": ""})
    print(f"  -> {len(texts)} chunks, embedding ...")
    if texts:
        rc.save_index(index_name, rc.embed(texts), metas)
        print(f"  saved {index_name} ({len(texts)} chunks)")


def build_wiki():
    metas, texts = [], []
    subdirs = ["sources", "concepts", "entities", "syntheses"]
    files = [os.path.join(rc.WIKI_DIR, "overview.md")]
    for d in subdirs:
        files += glob.glob(os.path.join(rc.WIKI_DIR, d, "*.md"))
    files = [f for f in files if os.path.isfile(f)]
    print(f"wiki/: {len(files)} pages")
    for path in files:
        md = open(path, encoding="utf-8", errors="ignore").read()
        rel = os.path.relpath(path, rc.WIKI_DIR).replace("\\", "/")
        for j, ch in enumerate(rc.chunk_wiki_md(md)):
            head = ch.splitlines()[0].lstrip("# ").strip() if ch.startswith("#") else ""
            texts.append(ch)
            metas.append({"id": f"{rel}#{j}", "text": ch,
                          "source": rel, "path": path,
                          "kind": "wiki", "heading": head,
                          "wikilink": f"[[wiki/{rel[:-3]}]]"})
    print(f"  -> {len(texts)} chunks, embedding ...")
    if texts:
        rc.save_index("index_wiki", rc.embed(texts), metas)
        print(f"  saved index_wiki ({len(texts)} chunks)")


def build_wiki_clause():
    """C3+ retrieval fix: build index_wiki_clause with clause-aware (H3/bullet/table-row)
    chunking so each clause statement is its own retrievable unit, and store the clause-number
    tokens per chunk so the retriever can apply a clause-match boost."""
    metas, texts = [], []
    subdirs = ["sources", "concepts", "entities", "syntheses"]
    files = [os.path.join(rc.WIKI_DIR, "overview.md")]
    for d in subdirs:
        files += glob.glob(os.path.join(rc.WIKI_DIR, d, "*.md"))
    files = [f for f in files if os.path.isfile(f)]
    print(f"wiki/ (clause-aware): {len(files)} pages")
    for path in files:
        md = open(path, encoding="utf-8", errors="ignore").read()
        rel = os.path.relpath(path, rc.WIKI_DIR).replace("\\", "/")
        for j, (ch, clauses) in enumerate(rc.chunk_wiki_md_clause(md)):
            head = ch.splitlines()[0].lstrip("# ").strip() if ch.startswith("#") else ""
            texts.append(ch)
            metas.append({"id": f"{rel}#c{j}", "text": ch,
                          "source": rel, "path": path,
                          "kind": "wiki", "heading": head, "clauses": clauses,
                          "wikilink": f"[[wiki/{rel[:-3]}]]"})
    print(f"  -> {len(texts)} chunks, embedding ...")
    if texts:
        rc.save_index("index_wiki_clause", rc.embed(texts), metas)
        print(f"  saved index_wiki_clause ({len(texts)} chunks)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="print LM Studio model IDs and exit")
    ap.add_argument("--only", choices=["raw", "wiki"], help="build only one index")
    ap.add_argument("--heading-raw", action="store_true",
                    help="build index_raw_h with clause/heading-aware chunking (standards only)")
    ap.add_argument("--wiki-clause", action="store_true",
                    help="build index_wiki_clause (clause-aware wiki chunks for the C3+ fix)")
    args = ap.parse_args()

    if args.check:
        print("LM Studio models loaded in the Local Server:")
        try:
            for mid in rc.list_models():
                print("  -", mid)
            print(f"\nCHAT_MODEL  = {rc.CHAT_MODEL!r}\nEMBED_MODEL = {rc.EMBED_MODEL!r}")
            print("If these IDs differ from the list above, edit them in rag_common.py")
        except Exception as e:
            print(f"  ERROR reaching {rc.LM_STUDIO}: {e}\n  Is the Local Server running?")
        sys.exit(0)

    if args.wiki_clause:
        build_wiki_clause()              # builds index_wiki_clause only (C3+ fix)
        print("done.")
        sys.exit(0)

    if args.heading_raw:
        build_raw(heading=True)          # builds index_raw_h alongside the original
    elif args.only != "wiki":
        build_raw()
    if args.only != "raw" and not args.heading_raw:
        build_wiki()
    print("done.")
