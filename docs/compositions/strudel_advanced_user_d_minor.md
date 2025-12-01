# Strudel Advanced Live Set — D Minor

Paste-ready sections designed for richer rhythm, harmony, and evolving texture. These mirror the D minor live set but go deeper: polyrhythms, Euclidean layering, controlled modulation, and performance-friendly toggles.

Notes
- Global: `scale("D:minor")`, tempo around 108–112 BPM feels right; adjust `.fast/.slow` to taste.
- Use `.gain()` and `.pan()` to balance the stack; avoid clipping.
- Keep one section active at a time while learning; then stack selectively.

## Advanced Intro — evolving pads + sparse rhythm

```strudel
// Atmospheric bed: supersaw+hammond morphing; slow modulation
let introPad = stack(
  s("supersaw").note("[d3 f3 a3] [c3 e3 g3]").slow(4)
    .lpf(sine.slow(4).range(1200, 5000))
    .gain(0.7).room(0.4).roomsize(0.5).pan(sine.slow(8)),
  s("superhammond").note("[d2 f2 a2] [c2 e2 g2]").slow(6)
    .coarse(8).crush(sine.slow(8).range(2, 6))
    .gain(0.55).room(0.35).roomsize(0.6).pan(sine.slow(10))
)

// Sparse kick anchors; Euclidean variant
let introPulse = s("bd(3,16)").gain(0.5).shape(0.15).hpf(80)

stack(introPad, introPulse)
```

## Groove A — Euclidean kit stack + melodic ostinato

```strudel
// Kit: complementary Euclidean layers
let kickA   = s("bd(3,8) bd(2,8)").gain(0.9).shape(0.25)
let snareA  = s("sd(3,8) [~ sd ~ sd]").gain(0.8)
let hatsA   = s("hh*16").gain(0.6).hpf(6000).hpq(0.7)
let percA   = s("rim(5,16)").gain(0.5).pan(tri.slow(6))

// Bass ostinato with gentle drive
let bassA = n("0 -3 -5 0 -7 -5").scale("D:minor").note().s("sine")
  .gain(0.7).hpf(40).lpf(2200).shape(0.2).pan(0)

// Melody: restrained motif, slight swing via fast/slow alternation
let leadA = note("[d4 f4 a4] [c4 e4 g4] d4 f4 a4 c5")
  .slow(2).gain(0.7)
  .lpf(sine.slow(3).range(1500, 4500)).pan(sine.slow(8))

stack(kickA, snareA, hatsA, percA, bassA, leadA)
```

## Groove B — polyrhythms + syncopated bass

```strudel
// Polyrhythm: 5/4 over 4/4 feel; hats and toms offset
let kickB = s("bd(3,8)").gain(1.0).shape(0.3)
let snareB = s("sd(3,8)").gain(0.85)
let hatsB = s("hh*10").fast(1.25).gain(0.55).hpf(7000)
let tomsB = s("mt(5,16) lt(7,16)").fast(1.4).gain(0.5).pan(saw.slow(9))

// Syncopated minor bass: emphasize offbeats
let bassB = n("0 ~ -5 ~ -3 ~ 0 ~ -7 ~").scale("D:minor").note().s("sine")
  .fast(1.2).gain(0.75).lpf(1800).shape(0.25).pan(0)

// Lead with kaleidoscopic pan; texture modulation
let leadB = note("d4 a4 f4 d5 c5 a4 f4 d4").fast(0.9)
  .lpf(tri.slow(4).range(1600, 4200))
  .crush(sine.slow(7).range(2, 6))
  .pan(sine.slow(12)).gain(0.7)

stack(kickB, snareB, hatsB, tomsB, bassB, leadB)
```

## Break — contrast via halftime, FX focus, minimal rhythm

```strudel
// Halftime texture: widen space, reduce rhythmic density
let padBreak = s("superhammond").note("[d3 f3 a3] [c3 e3 g3]").slow(8)
  .room(0.5).roomsize(0.8)
  .coarse(6).crush(sine.slow(6).range(3, 7))
  .pan(sine.slow(16)).gain(0.6)

let fxBreak = s("cy").slow(16)
  .lpf(sine.slow(5).range(1200, 6000))
  .delay(sine.slow(7).range(0.1, 0.35)).decay(0.6)

let ghostKick = s("bd(2,16)").gain(0.35).shape(0.15).hpf(60)

stack(padBreak, fxBreak, ghostKick)
```

## Finale — layered Euclidean, bass push, evolving lead

```strudel
// Dense kit: interplay of multiple Euclidean accents
let kickF = s("bd(3,8) bd(5,16)").gain(1.0).shape(0.35)
let snareF = s("sd(5,16) sd(3,8)").gain(0.9)
let hatsF = s("hh*14").gain(0.6).hpf(8000)
let percF = s("cp(7,16) rim(5,16)").fast(1.2).pan(sine.slow(6)).gain(0.55)

// Bass push: tighter envelope, slightly faster
let bassF = n("0 -3 -5 0 -7 -5 -3 0").scale("D:minor").note().s("sine")
  .fast(1.35).gain(0.8).lpf(1600).shape(0.3).pan(0)

// Lead evolves: controlled filter sweep and stereo movement
let leadF = note("d4 f4 a4 c5 a4 f4 d4 c4 d4 f4 a4 d5")
  .fast(1.05)
  .lpf(sine.slow(6).range(1400, 5200))
  .pan(tri.slow(7)).gain(0.75)

stack(kickF, snareF, hatsF, percF, bassF, leadF)
```

## Performance Tips
- Start with a single layer; add hats or perc to taste, then bass, then lead.
- Use `.fast(x)` on hats/perc for subtle swing; `.slow(x)` on pads to open space.
- Texture control: `lpf`/`hpf` with `sine/tri/saw` creates evolving timbre without abrupt changes.
- Halftime: reduce `.fast` on kit, increase `room/roomsize` on pads, and keep a ghost kick.
- Finale: ensure headroom; reduce `.gain` slightly across stack or lower `.shape` on kick.