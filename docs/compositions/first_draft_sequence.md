# First Draft Sequence (Deterministic, Domain-True)

This sequence maps sections of the live set to authentic snippets selected from domain docs and chunks. All references point to locally generated sets.

- Strudel latest: `docs/compositions/strudel_latest.md`
- Hydra latest: `docs/compositions/hydra_latest.md`
- Provenance report: `data/processed/indexes/compositions_report.json`

## 1) Orchestral Intro (visual focus)
- Hydra: use Snippet 8–10 (`osc(10).rotate(...).out(o1)`) for slow rotation and gradient wash.
- Tempo: keep audio minimal or silence; prepare visual palette.

## 2) Rhythm Foundation (drums)
- Strudel: Snippet 1–4 (`stack([...])`) establish kick/snare/hat grid.
- Vary structure by alternating between Snippet 2 and 3 to introduce movement.

## 3) Bassy + Melodic Narrative
- Strudel: Snippet 5–7 stacks with toms/rims; gradually introduce `note`/`scale` patterns from later snippets when present.
- Dynamics: increase `gain` and `legato` usage where applicable.

## 4) Crunchy Popsynth Layer
- Strudel: add layered stacks (Snippet 8–10) emphasizing hi-hats and syncopation; if `clip`/`legato` present, prioritize them.
- Hydra: add `gradient` overlays from Snippet 7.

## 5) Reverse Bass + Drive
- Strudel: select denser stack patterns (Snippets 7–9) to intensify drive; look for `euclid`/`fast`/`slow` tokens in later sets.
- Hydra: rotate and modulate visuals to match energy.

## 6) 80s Synth Palette
- Strudel: prefer snippets containing `saw` or clearly melodic stacks; if `note`/`arp` snippets present, weave them in.
- Hydra: increase color saturation; blend `shape` overlays for a retro feel.

## 7) Perfect Fifths + Arpeggiation
- Strudel: when `note`/`arp` snippets are available, highlight them here; otherwise, maintain rhythmic clarity with space.
- Transition: reduce drums briefly to foreground arpeggios.

## 8) Choir + Nature (Windship)
- Strudel: if `choir` or vocal-like pattern tokens appear, feature them; otherwise, thin percussion for an airy close.
- Hydra: slow gradients and gentle rotation, possibly noise-based texture.

## Operational Notes
- Only use code present in the latest sets; do not invent snippets.
- Maintain deterministic selection; updates overwrite `*_latest.md` and are recorded in `compositions_report.json`.
- Audio/visual transitions should avoid abrupt changes; prioritize slow ramps.