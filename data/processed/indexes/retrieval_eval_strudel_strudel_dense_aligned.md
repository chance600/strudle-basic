# Retrieval Evaluation

- Queries: 10
- Model: BAAI/bge-small-en
- Top-k: 10
- Latency (ms): mean=71.09, median=27.18, p95=131.91
- Precision by domain:
  - strudel: 1.000
- Keyword hit rate by domain:
  - strudel: 0.680
- Catalog hit rate by domain:
  - strudel: 0.640

## Sample Queries
- `strudel stack` → domain `strudel`, latency 131.91 ms, precision@10: 1.000, catalog@10: 0.000
- `strudel slow` → domain `strudel`, latency 49.06 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel stack` → domain `strudel`, latency 13.10 ms, precision@10: 1.000, catalog@10: 0.000
- `strudel slow` → domain `strudel`, latency 32.47 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel REPL` → domain `strudel`, latency 95.43 ms, precision@10: 1.000, catalog@10: 0.700
- `strudel samples` → domain `strudel`, latency 16.96 ms, precision@10: 1.000, catalog@10: 0.700
- `strudel slow` → domain `strudel`, latency 21.89 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel read_beatsstack` → domain `strudel`, latency 313.61 ms, precision@10: 1.000, catalog@10: 1.000
- `strudel stack` → domain `strudel`, latency 14.82 ms, precision@10: 1.000, catalog@10: 0.000
- `strudel slow` → domain `strudel`, latency 21.60 ms, precision@10: 1.000, catalog@10: 1.000