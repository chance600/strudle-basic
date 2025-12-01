**Objectives**
- Build a local agent that reliably understands and generates Strudel, Dirt/SuperDirt/SuperCollider, and Hydra code from natural language, including set templates and audiovisual compositions.
- Guarantee correctness: only use real functions/idioms; validate by executing in Strudel/Hydra and via OSC to SuperDirt.
- Keep it fully local-first, with optional GPU/remote acceleration when needed.

**Assumptions & Constraints**
- Target machine: macOS (Apple Silicon likely) with constrained GPU; optimize for quantized inference (e.g., `llama.cpp`/Ollama). 
- Licensing: prefer permissive, open models/tools; avoid noncommercial-only unless acceptable.
- Accuracy over speed: we will validate outputs via runtime checks, not just static text.

**Architecture Overview**
- Agent core: local LLM + Retrieval-Augmented Generation (RAG) + tool-use.
- Knowledge base: crawled docs, tutorials, API references, and curated examples.
- Tool adapters:
  - Strudel Runner: browser-controlled REPL (Playwright) or embedded web app exposing `/eval` endpoints; captures runtime errors/logs.
  - Hydra Runner: browser-controlled canvas with frame capture; returns errors and a preview.
  - SuperDirt/SC Adapter: OSC sender to SuperDirt (SuperCollider), log streaming, basic health checks.
- Evaluator: syntax checks, runtime execution, heuristic quality scoring, and human-in-the-loop review.

**Corpus & Ingestion**
- Primary sources (to be ingested and versioned):
  - Strudel Workshop: `https://strudel.cc/workshop/getting-started/`
  - Strudel docs index: `https://urswilke.github.io/strudel/#doc-0` … `#doc-193` (full numbered series)
  - Interactive Strudel: `https://urswilke.github.io/strudel/` (for code validation)
  - Hydra docs: `https://hydra.ojack.xyz/` (API reference: `https://hydra.ojack.xyz/api/`)
  - SuperDirt: `https://github.com/musikinformatik/SuperDirt` (README and wiki), SuperCollider: `https://doc.sccode.org/`
  - TidalCycles references for Dirt semantics: `https://tidalcycles.org/` (to confirm Dirt parameter conventions)
  - Video references: e.g., `https://www.youtube.com/watch?v=EA4F4OvQpao` (transcripts)
- Ingestion steps:
  - Crawl Strudel docs (`#doc-0..193`), save HTML and cleaned text. Preserve anchors and code blocks.
  - Download workshop pages; extract examples.
  - Transcribe referenced videos; align timestamps to code snippets if visible.
  - Pull Hydra API docs; extract function names, signatures, defaults.
  - Collect SuperDirt docs; map OSC parameters, sample naming conventions, and common workflows.
  - Store all sources in `data/raw/` with provenance metadata (URL, timestamp, hash).

**Processing & Knowledge Representation**
- Clean and chunk documents with code-aware segmentation (short chunks for function definitions, longer for tutorials).
- Create catalogs:
  - Strudel operators/functions with descriptions and example snippets.
  - Hydra functions and parameter semantics.
  - Dirt/SuperDirt parameters (e.g., sample triggers, envelopes, filters), OSC endpoint map.
  - Common idioms/templates (e.g., rhythmic structures, transitions, visual shaders).
- Represent knowledge in a small schema:
  - `Function(name, suite, signature, description, examples, refs)`
  - `Idiom(name, intent, code, constraints, refs)`
  - `Template(name, type[audio|visual|set], slots, examples)`
- Build a lightweight knowledge graph for cross-suite relations (e.g., “Strudel pattern X controls Hydra parameter Y”).

**Modeling Strategy**
- Baselines (local inference):
  - LLM options: `Llama 3.1 8B Instruct`, `Qwen2.5 7B Instruct`, `Mistral 7B Instruct` (quantized for Mac via Ollama or `llama.cpp`).
  - Tradeoffs:
    - Llama 3.1: strong general reasoning, good instruction-following; larger memory footprint.
    - Qwen2.5: strong code understanding; sometimes better with non-English/edge cases.
    - Mistral 7B: efficient, good coding baseline; lighter.
  - Recommendation: start with `Llama 3.1 8B Instruct` via Ollama, add RAG, then evaluate alternatives.
- RAG:
  - Use `LlamaIndex` or `Haystack` with embeddings from `bge-m3` or `nomic-embed-text`.
  - Chunk size tuned for code blocks (~256–512 tokens) with overlap; store metadata (suite, doc id, anchor).
- Fine-tuning (if RAG isn’t enough):
  - LoRA via `unsloth` or `Axolotl` with curated instruction set (task → code + explanation + execution logs).
  - DPO/SFT mix: prefer SFT initially; add DPO with pairwise preferences from runtime outcomes and human choices.
- Prompting/programming:
  - Instruction templates with explicit constraints: “Only use documented functions; include runnable code; provide short rationale.”
  - Use `DSPy` or prompt optimizers to tune retrieval and step-by-step generation.

**Tool-Use Integration**
- Strudel Runner:
  - Approach A: Playwright controls `https://urswilke.github.io/strudel/`, injects code into REPL, captures console/logs.
  - Approach B: Host a local Strudel build (Node/JS) exposing HTTP/WS endpoints (`/eval`, `/status`).
  - Returns: syntax/runtime errors, execution metadata, optional audio analysis (RMS, onset counts via WebAudio).
- Hydra Runner:
  - Browser session with Hydra loaded; evaluate code; capture a sequence of frames or short video; return errors.
- SuperDirt/SC Adapter:
  - Start SuperCollider with SuperDirt; expose health checks; send OSC patterns (from Strudel or Tidal-like DSL mappings).
  - Log SC post window output; verify sample triggers and parameter changes.

**Evaluation & Validation**
- Static checks: presence of only documented functions/operators; signature conformance.
- Runtime checks:
  - Strudel: eval snippet → no errors; optional audio metrics (non-silent output, bounded peak levels).
  - Hydra: eval snippet → frames rendered; no API errors.
  - SuperDirt: OSC sent → SC logs confirm events; basic audio sanity.
- Quality scoring:
  - Heuristics: rhythmic diversity, parameter variation, temporal structure for audio; visual variation, stability for Hydra.
  - Preference modeling: collect human ratings; train a lightweight PRM/scorer.
- Regression suite: curated tasks (e.g., “Generate a 4-bar polyrhythm with a stutter transition and complementary Hydra visuals”), verified against expected properties.

**Local Stack & Ops**
- Dependencies:
  - Python: `requests`, `bs4`, `lxml`, `tqdm`, `playwright` (optional), `pydantic` (for schemas), `uvicorn`/`fastapi` (if we expose local endpoints).
  - Node: for hosting Strudel/Hydra locally later; `pnpm` preferred for reproducibility.
  - LLM runtime: Ollama for inference; `llama.cpp` as alternative; RAG via `LlamaIndex`/`Haystack`.
- Data management:
  - Provenance metadata embedded with each chunk; hashing for deduplication.
  - Keep raw and processed data separate; version processed sets by date and pipeline hash.

**Milestones**
- M0: Scaffold repo; crawl Strudel docs; transcribe initial videos; set up embeddings and RAG.
- M1: Build Strudel/Hydra runners; integrate simple eval pipeline; establish regression tests.
- M2: Instruction dataset v1; prompt tuning; measure baseline performance with RAG.
- M3: Optional LoRA fine-tune; introduce DPO with runtime/human preferences.
- M4: SuperDirt/SC integration; end-to-end AV generation tasks.
- M5: Polish templates for sets; add human-in-the-loop tools for rapid iteration.

**Open Questions (for you)**
- Hardware constraints: Apple Silicon specs (RAM/cores)? Ok to use remote GPU if needed?
- License preferences (Apache/MIT vs. model-specific restrictions)?
- Priorities: audio-first, visuals-first, or balanced? Specific genres or visual styles to emphasize?

**Next Actions**
- Crawl Strudel docs and store raw/clean data.
- Set up RAG with embeddings; index the initial corpus.
- Build Strudel/Hydra runners (Playwright-based) and minimal eval checks.
- Start drafting the instruction dataset from curated tasks and examples.