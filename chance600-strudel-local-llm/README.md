# Strudel Local LLM Composer (chance600)

A standalone, offline-only Strudel/Tidal composer UI with a local LoRA adapter over a Hugging Face base model. Includes dataset extraction from authentic docs, LoRA training, a local serving endpoint (`11534`) with CORS for the UI, optional proxy to Ollama, guardrails via registry validation and preflight, and a full audit trail.

## Layout

- `docs/editor/conductor.html` — Dual-pane UI with Compose panel, effects/macros, visuals, audit
- `docs/editor/assets/conductor.js` — Scene-aware generation, local-llm integration, registry validation, audit
- `scripts/` — HF download helper, dataset extraction, LoRA training, serving, proxy, registry/validator
- `data/models/` — Base model (HF), adapter output, datasets (created locally)
- `data/processed/indexes/` — Strudel function registry JSON (expected to be copied into this repo or generated)

## Quick Start

1. `python -m http.server 8000` and open `http://localhost:8000/docs/editor/conductor.html`
2. Prepare the HF base model:
   - `python -m pip install -r requirements.txt`
   - `export HUGGINGFACE_HUB_TOKEN='<token>'`
   - `python scripts/hf_download_base.py`
3. Dataset (authentic docs):
   - Place Strudel docs under `data/raw/strudel_docs/`
   - `python scripts/extract_strudel_code.py data/raw/strudel_docs data/models/datasets/strudel_corpus.txt`
4. Train adapter (low-impact):
   - `python scripts/train_lora.py data/models/base data/models/datasets/strudel_corpus.txt data/models/strudel_lora 400 256`
5. Serve adapter:
   - `python scripts/serve_lora.py data/models/base data/models/strudel_lora 11534`
6. Compose in UI:
   - Select `local-llm` and Test Model; Generate with “Match Scene” on. Unknown ops and preflight shown in footer; export audit.

## Make Targets

- `serve`, `dataset_strudel`, `train_lora`, `serve_lora`, `llm_proxy`

## Notes

- Offline-only; authentic docs only; guardrails enforced; audit trail saved in localStorage.

