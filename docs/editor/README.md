# Conductor

Offline-first editor and performance controller for Strudel and Hydra.

## Features
- Section tabs from plan JSON with duration headers
- Editor with effect sliders and macro buttons
- Validator against real Strudel function registry
- WebMIDI mapping for CC and note controls
- Audio analyzer driving visual presets (no CDNs)
- Copy and Download for quick transfer to Strudel editor

## Usage
- Serve: `python -m http.server 8000`
- Open: `http://localhost:8000/docs/editor/conductor.html`
- Registry: `make strudel_registry`
- Validate session: `make strudel_validate`

## Notes
- All assets are local; no synthetic or mock systems
- Visuals panel references local Hydra harness artifacts
