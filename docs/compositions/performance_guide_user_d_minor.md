# Performance Guide: User D minor Cinematic Set

Derived deterministically from `plan_user_d_minor.json`. This guide outlines transitions and triggering strategy to “hear and see” the piece in alignment with your `vision.md`.

## Setup
- SuperCollider: boot and start SuperDirt.
  - `s.boot;` then `SuperDirt.start;`
  - Optional: load local samples if you add any: `~dirt.loadSamples("/Users/alec/VS/music-projects/strudle-basic/docs/compositions/samples");`
- TidalCycles: open `docs/compositions/user_d_minor.tidal`.

## Sections and Triggers
Timeline uses bars at 120 BPM.

### Intro (8 bars)
- Start `d1` (pad), then `d2` (fifth drone) after 2–4 bars.
- Keep `gain` conservative to preserve headroom.
- Visuals: soft Hydra patterns with slow modulation (use hydra_latest.md offline harness). 

### Build (16 bars)
- Bring in `d3` (arp) at bar 8; pan LFO widens stereo field.
- Add `d4` (lead) at bar 12 with `delay` for 80s vibe.
- Introduce `d5` (pop synth) with `coarse/crush` at bar 16.
- Add rhythm: `d7` (bd), `d8` (hh), `d9` (cp); adjust gains.

## Transitions
- Use `solo dX` / `unsolo dX` for clean entry/exit.
- For softer transitions: `xfade` between tracks or reduce `gain` before stopping.
- `hush` stops all.

## Optional Enhancements (Deterministic)
- If you add local samples for orchestral/choir/808/nature:
  - Strings/brass: layer against `d1/d2` for “Cornfield Chase” feel.
  - Choir: substitute one pad layer (e.g., `s "choir"`) for choral timbre.
  - 808: add `d10 $ s "808bd*4" # gain 0.9` in drops.
  - Reverse: `d11 $ s "808bd" # rev 1 # gain 0.7` sparingly.
- Keep modulation deterministic (e.g., `slow`, `range`, `fast`) rather than random.

## Samples Integration (Deterministic)
- Folder structure: place authentic audio in `docs/compositions/samples/<bank>/...` (e.g., `strings/`, `choir/`, `808/`, `nature/`).
- Generate manifest: `python scripts/generate_samples_manifest.py --samples-dir docs/compositions/samples --output docs/compositions/samples_manifest.json`.
- Load in SuperCollider: `~dirt.loadSamples("/absolute/path/to/docs/compositions/samples");`.
- Tidal usage once loaded:
  - `d12 $ s "strings" # n "0 1 2"` (indices reflect file order within the bank)
  - `d13 $ s "choir"   # n "0*4" # room 0.7 # lpq 0.2`
- Automation readiness: the manifest enables future tooling to select banks and indices deterministically based on tags.

### Approved Fetch (Optional)
- Prepare sources: edit `docs/compositions/sample_sources.template.json` with real CC0/public-domain URLs and bank names.
- Dry-run: `python scripts/fetch_samples.py --config docs/compositions/sample_sources.json --dest-root docs/compositions/samples`
- Execute (approval-gated): `python scripts/fetch_samples.py --config docs/compositions/sample_sources.json --dest-root docs/compositions/samples --execute`
- Regenerate manifest and compose stubs:
  - `python scripts/generate_samples_manifest.py --samples-dir docs/compositions/samples --output docs/compositions/samples_manifest.json`
  - `python scripts/compose_samples_tracks.py --manifest docs/compositions/samples_manifest.json --output docs/compositions/sample_tracks_user_d_minor.tidal`

## Visuals
- Use `docs/compositions/hydra_latest.md` as an offline reference.
- Prefer snippets featuring `osc`, `kaleidoscope`, `pixelate`, `rotate`, `scale` keyed to musical sections.

## Benchmarks / Checks
- Audio: confirm SuperDirt logs show synths/samples loaded; no missing sample errors.
- Tidal: each `dX` runs without errors; ops match plan: `room`, `roomsize`, `lpf/lpq`, `hpf/hpq`, `pan`, `fast`, `coarse`, `crush`, `delay`, `decay`, `gain`.
- Visual: hydra harness loads offline; screenshots exist.