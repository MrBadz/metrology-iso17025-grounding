# Release steps — GitHub + Zenodo

A one-time checklist to publish this repository and mint a citable DOI.

## 0. Pre-flight (already done)

- [x] Author, affiliation, ORCID, email set in `CITATION.cff`, `LICENSE`, `LICENSE-docs`
- [x] No manuscript drafts / reviewer responses / Office files in the repo
- [x] No hardcoded personal paths or secrets in `scripts/`
- [x] Dual license in place (MIT for code, CC BY 4.0 for docs/data)
- [x] ISO/ILAC/JCGM copyright disclaimer in `docs/DISCLAIMER.md`

## 1. Initialize git locally

> Two stray folders may exist from setup — delete both in File Explorer first:
> a partial **`.git/`** folder, and **`scripts/__pycache__/`** (Python bytecode;
> harmless and gitignored, but tidy to remove). Then:

```bash
cd "metrology-iso17025-grounding"
git init
git add -A
git commit -m "Initial release: ISO/IEC 17025 grounding skill + benchmark (v1.0.0)"
```

## 2. Create the GitHub repo and push

```bash
# create an EMPTY repo on github.com first (no README/license), then:
git remote add origin https://github.com/<your-username>/metrology-iso17025-grounding.git
git branch -M main
git push -u origin main
```

Suggested repo description:
> Reproducible benchmark + reusable domain skill for grounding small local LLMs
> on ISO/IEC 17025 metrology. ~900-token skill raised accuracy 30% → 83%.

Suggested topics: `iso-17025`, `metrology`, `llm`, `hallucination`, `rag`,
`benchmark`, `local-llm`, `measurement-uncertainty`.

## 3. Connect Zenodo (for a DOI)

1. Sign in at https://zenodo.org with your GitHub account.
2. Go to **Settings → GitHub**, find `metrology-iso17025-grounding`, toggle it **ON**.
3. Back on GitHub: **Releases → Draft a new release**.
   - Tag: `v1.0.0`  ·  Title: `v1.0.0 — Initial release`
   - Describe the contents; **Publish release**.
4. Zenodo automatically archives the release and issues a DOI (this can take a
   minute). A version DOI and a "concept" (all-versions) DOI are created.

## 4. Backfill the DOI

Once Zenodo shows the DOI, update these and commit again (no need for a new
release unless you want the badge in the archived copy):

- `CITATION.cff` → uncomment/fill `doi:` and `repository-code:`
- `README.md` → replace `https://doi.org/XX.XXXX/zenodo.XXXXXXX` in the citation
  block; optionally add the Zenodo DOI badge at the top:

  ```markdown
  [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.XXXXXXX.svg)](https://doi.org/10.5281/zenodo.XXXXXXX)
  ```

## 5. (Optional) Cross-link from the paper

Add the DOI / repo URL to the IMSA 2026 extended abstract's data-availability
statement so reviewers and readers can find the artifacts.

## Notes

- The RAG **source vault** (`vault/`) is intentionally git-ignored — it holds
  copyrighted standards PDFs. Do **not** add it to the public repo. C0/C1 run
  without it; C2/C2H/C3 need users to supply their own. See `scripts/README.md`.
- If you later re-run at a different token budget or with corrected document
  designations, branch a new benchmark variant and re-run **all** conditions —
  never mix versions (see `skill/metrologySkill_benchmark.md`).
