# Strudel Local Sample Mapping — Practical Guide

Purpose
- Mirror phrasing and groove from your SuperDirt/Tidal kits in Strudel without external CDNs.
- Focus on rhythm shapes, Euclidean accents, macro dynamics, and arrangement rather than exact sample identity.

Principles
- Rhythm-first: reproduce kit feel via Euclidean patterns (e.g., `bd(3,8)`, `sd(5,16)`, `hh*14`).
- Macro dynamics: use `.gain`, `.shape`, `.lpf/.hpf`, `.pan` to sculpt timbre.
- Arrangement: deploy sections and fills deterministically; pivot harmony for narrative.

Workflow
1) Identify the kit’s macro roles in your Tidal set:
   - Kick anchors, snare backbeats/ghosts, hat texture, occasional tom/perc accents.
2) Rebuild the feel using Strudel built-ins:
   - Kicks: `s("bd(3,8) bd(5,16)")` with `.shape(0.25)` and `.lpf(600–900)`.
   - Snares: `s("sd(3,8) sd(5,16)")` with room (`.room(0.35).roomsize(3)`).
   - Hats: `s("hh*12")` or Euclidean `hh(13,16)` with `.hpf(5–8k)`, `.shape(0.3)`.
   - Perc: `rim/cp/mt/lt` with `.pan(sine|tri)` for movement.
3) Layer harmonic material:
   - Pads/leads via `supersaw/superhammond/sine`, modulate `lpf/pan/room` slowly.
   - Bass ostinatos: `n("…").scale("D:minor").note().s("sine")` with `.lpf(1.6–2.2k)`.

Example (kit feel + bass ostinato)
```strudel
let kick = s("bd(3,8) bd(5,16)").shape(0.3).lpf(800).gain(0.95);
let snare = s("sd(5,16)").room(0.35).roomsize(3).gain(0.9);
let hats = s("hh(13,16)").hpf(6500).shape(0.35).gain(0.65);
let bass = n("0 -3 -5 0 -7 -5 -3 0").scale("D:minor").note().s("sine")
  .lpf(1600).gain(0.8).pan(0);
stack(kick, snare, hats, bass)
```

Fills and Accents
- Hats burst: `hh(15,16)` briefly replaces hats for 1–2 bars.
- Tom run: `mt(5,16) lt(7,16)` adds polyrhythmic movement.
- Finale accent: `oh(3,8).fast(2)` lifts end-of-phrase.

Harmonic Pivots
- Bb pivot: `scale("Bb:maj")` lead phrase for contrast, return to `D:minor`.
- F pivot: `scale("F:maj")` lead phrase for brightness.

Best Practices
- Keep it local: use built-ins and your session patterns; avoid remote sample loads.
- Balance headroom: reduce `.gain` slightly when stacking dense kit + lead.
- Deterministic changes: prefer copied fills and pivots over probabilistic randomness.
- Document favorites: save your best grooves as separate blocks for fast recall.