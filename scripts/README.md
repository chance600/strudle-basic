# Scripts Overview

Deterministic, privacy-preserving tooling for processing docs, validating content, embedding chunks, evaluating retrieval, and composing sets.

## Common Commands
- Process corpus: `python scripts/process_corpus.py --input-dir data/raw --output-dir data/processed`
- Validate & enhance: `python scripts/validate_and_enhance.py --processed-dir data/processed`
- Clean index: `python scripts/clean_index.py --processed-dir data/processed --output data/processed/indexes/content_index_rebuilt.json`
- Reindex chunks: `python scripts/reindex_chunks.py --processed-dir data/processed`
- Embed chunks (dense): `python scripts/embed_chunks.py --processed-dir data/processed --output-dir data/processed/indexes --model BAAI/bge-small-en`
- Embed per-domain (FAISS-free): `HF_HOME=./data/models python scripts/embed_chunks.py --processed-dir data/processed --output-dir data/processed/indexes --model BAAI/bge-small-en --domain strudel --source chunks --no-faiss`
- Evaluate retrieval (keyword): `python scripts/evaluate_retrieval.py --processed-dir data/processed --mode keyword --domain hydra --top-k 10`
- Evaluate retrieval (dense_numpy): `python scripts/evaluate_retrieval.py --processed-dir data/processed --mode dense_numpy --domain supercollider --top-k 10 --emb-npy data/processed/indexes/embeddings_supercollider.npy --emb-meta data/processed/indexes/embeddings_meta_supercollider.json`
- Suggest Strudel plan: `python scripts/suggest_plan.py --domain strudel --top-k 12 --processed-dir data/processed --cheatsheet docs/cheatsheets/strudel.md --out docs/compositions --report docs/compositions/orchestrate_user_d_minor_report.json --query "phrasing transitions dynamics"`
- Orchestrate sets: `python scripts/orchestrate_sets.py --plan docs/compositions/plan_user_d_minor.json --domain strudel --cheatsheet docs/cheatsheets/strudel.md --out docs/compositions --report docs/compositions/orchestrate_user_d_minor_report.json`
- Hydra adapter (static): `python scripts/adapter_hydra.py --code-file data/raw/hydra_docs/docs/getting\ started_1762214830.html --static --timeout 3 --output-json data/processed/indexes/adapter_hydra_report.json --screenshot data/processed/indexes/hydra_adapter_output.png`
- Strudel adapter (static render): `python scripts/adapter_strudel.py --input data/raw/strudel_docs/doc_127.txt --output-dir data/processed/indexes`

## Conventions
- Inputs under `data/raw` are authentic public docs/transcripts.
- Outputs under `data/processed` include chunks, function catalogs, indexes, and evaluations.
- Use `--static` harness modes to avoid networks/CDNs; screenshots confirm offline rendering.

## Tips
- Use `make` targets in the project root for reproducible pipelines.
- Preview docs with `python -m http.server 8000` from the repo root and open `http://localhost:8000/docs/index.html`.