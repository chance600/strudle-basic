**Per-Domain FAISS Artifacts**
- `data/processed/indexes/faiss_hydra.index` with `embeddings_meta_hydra.json` count `139`.
- `data/processed/indexes/faiss_supercollider.index` with `embeddings_meta_supercollider.json` count `564`.
- `data/processed/indexes/faiss_strudel.index` with `embeddings_meta_strudel.json` count `777`.

**Dense Evaluation Metrics**
- Hydra
  - Queries: 10, Top-k: 10
  - Latency (ms): mean=24.81, median=7.96, p95=26.55
  - Precision (domain): `1.000`
  - Keyword hit rate: `0.02`
  - Catalog hit rate: `0.00`
  - Artifacts: `data/processed/indexes/retrieval_eval_hydra_hydra_dense_faiss.json`, `.md`
- SuperCollider
  - Queries: 10, Top-k: 10
  - Latency (ms): mean=25.23, median=9.16, p95=78.50
  - Precision (domain): `1.000`
  - Keyword hit rate: `0.39`
  - Catalog hit rate: `0.17`
  - Artifacts: `data/processed/indexes/retrieval_eval_supercollider_supercollider_dense_faiss.json`, `.md`
- Strudel
  - Queries: 10, Top-k: 10
  - Latency (ms): mean=59.17, median=9.55, p95=131.29
  - Precision (domain): `1.000`
  - Keyword hit rate: `0.68`
  - Catalog hit rate: `0.64`
  - Artifacts: `data/processed/indexes/retrieval_eval_strudel_strudel_dense_faiss.json`, `.md`

**Reproducibility Commands (FAISS)**
- Slice FAISS and embeddings per domain (deterministic, no re-encoding):
  - Hydra: `./.venv/bin/python scripts/slice_embeddings_by_domain.py --processed-dir data/processed --index-source indexes/content_index_rebuilt.json --domain hydra`
  - SuperCollider: `./.venv/bin/python scripts/slice_embeddings_by_domain.py --processed-dir data/processed --index-source indexes/content_index_rebuilt.json --domain supercollider`
  - Strudel: `./.venv/bin/python scripts/slice_embeddings_by_domain.py --processed-dir data/processed --index-source indexes/content_index_rebuilt.json --domain strudel`
- Evaluate per-domain dense (FAISS):
  - Hydra: `./.venv/bin/python scripts/evaluate_retrieval.py --processed-dir data/processed --mode dense --domain hydra --faiss-index data/processed/indexes/faiss_hydra.index --emb-meta data/processed/indexes/embeddings_meta_hydra.json --top-k 10 --out-suffix hydra_dense_faiss`
  - SuperCollider: `./.venv/bin/python scripts/evaluate_retrieval.py --processed-dir data/processed --mode dense --domain supercollider --faiss-index data/processed/indexes/faiss_supercollider.index --emb-meta data/processed/indexes/embeddings_meta_supercollider.json --top-k 10 --out-suffix supercollider_dense_faiss`
  - Strudel: `./.venv/bin/python scripts/evaluate_retrieval.py --processed-dir data/processed --mode dense --domain strudel --faiss-index data/processed/indexes/faiss_strudel.index --emb-meta data/processed/indexes/embeddings_meta_strudel.json --top-k 10 --out-suffix strudel_dense_faiss`

**Provenance**
- All inputs are real docs and transcripts from `data/raw/`.
- Artifacts are generated locally without external CDNs or synthetic code.
- FAISS indexes derive deterministically from global embeddings via domain slicing.
**Mode Comparison**
- Hydra
  - keyword: precision 0.46, latency mean 189.49784159194678ms, median 74.99881199328229ms, p95 80.37095901090652ms, keyword None, catalog None
  - dense_numpy: precision 1.0, latency mean 20.061341603286564ms, median 8.141499944031239ms, p95 25.83279204554856ms, keyword None, catalog None
  - dense: precision 1.0, latency mean 16.28675399115309ms, median 8.007333497516811ms, p95 23.552417056635022ms, keyword None, catalog None
- Supercollider
  - keyword: precision 0.95, latency mean 80.15978338662535ms, median 75.1414590049535ms, p95 91.533291968517ms, keyword None, catalog None
  - dense_numpy: precision 1.0, latency mean 23.04576669121161ms, median 8.765625534579158ms, p95 72.10524997208267ms, keyword None, catalog None
  - dense: precision 1.0, latency mean 18.371629319153726ms, median 8.614375547040254ms, p95 23.68583297356963ms, keyword None, catalog None
- Strudel
  - keyword: precision 0.82, latency mean 79.90344568388537ms, median 74.644582986366ms, p95 96.50754102040082ms, keyword None, catalog None
  - dense_numpy: precision 1.0, latency mean 19.153579080011696ms, median 9.105145989451557ms, p95 26.704041985794902ms, keyword None, catalog None
  - dense: precision 1.0, latency mean 17.5586539786309ms, median 7.891812478192151ms, p95 23.594207945279777ms, keyword None, catalog None

**Mode Comparison**
- Hydra
  - keyword: precision 0.46, latency mean 189.49784159194678ms, median 74.99881199328229ms, p95 80.37095901090652ms, keyword None, catalog None
  - dense_numpy: precision 1.0, latency mean 20.061341603286564ms, median 8.141499944031239ms, p95 25.83279204554856ms, keyword None, catalog None
  - dense: precision 1.0, latency mean 16.28675399115309ms, median 8.007333497516811ms, p95 23.552417056635022ms, keyword None, catalog None
- Supercollider
  - keyword: precision 0.95, latency mean 80.15978338662535ms, median 75.1414590049535ms, p95 91.533291968517ms, keyword None, catalog None
  - dense_numpy: precision 1.0, latency mean 23.04576669121161ms, median 8.765625534579158ms, p95 72.10524997208267ms, keyword None, catalog None
  - dense: precision 1.0, latency mean 18.371629319153726ms, median 8.614375547040254ms, p95 23.68583297356963ms, keyword None, catalog None
- Strudel
  - keyword: precision 0.82, latency mean 79.90344568388537ms, median 74.644582986366ms, p95 96.50754102040082ms, keyword None, catalog None
  - dense_numpy: precision 1.0, latency mean 19.153579080011696ms, median 9.105145989451557ms, p95 26.704041985794902ms, keyword None, catalog None
  - dense: precision 1.0, latency mean 17.5586539786309ms, median 7.891812478192151ms, p95 23.594207945279777ms, keyword None, catalog None