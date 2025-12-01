# User-Supplied Composition: D minor cinematic set

Provenance: This composition is provided by the user and saved as-is for local reference and performance. It uses domain-true Strudel/Tidal-style operators and maintains local, offline provenance.

```strudel
/* Cinematic pad (similar to the hollow choir pad) */
let pad =
  note("<[d3 f3 a3] [bb2 d3 f3] [f2 a2 c3] [c3 e3 g3]>*2")
    .s("sine")
    .room(0.6).roomsize(4)
    .lpf(1200).lpq(0.8)
    .decay(1.5)
    .gain(0.32);

/* Fifth drone: two triangles an octave apart */
let fifthDrone =
  stack(
    n("0").scale("D:minor").note().s("triangle").slow(4).gain(0.25),
    n("0").add(7).scale("D:minor").note().s("triangle").slow(4).gain(0.18)
  )
  .room(0.3).roomsize(3);

/* Arpeggio with eighth‑note feel (fast(2) doubles the default speed) */
let arp =
  n("0 2 4 7 9 7 4 2").scale("D:minor").note()
    .s("sine")
    .fast(2)
    .pan(sine.slow(8))
    .lpf(sine.slow(4).range(800, 4000))
    .gain(0.25);

/* 80s‑style lead: delayed sawtooth with a gentle low‑pass */
let lead80s =
  n("0 2 4 7 9 7 4 2").scale("D:minor").note()
    .s("sine")
    .delay(0.375)
    .lpf(2200).lpq(1.2)
    .gain(0.28);

/* Crunchy pop synth: square wave with downsampling & bit crush */
let popSynth =
  n("0 0 7 7 9 9 7 ~").scale("D:minor").note()
    .s("sine")
    .coarse(4).crush(6)
    .fast(2)
    .gain(0.22);

/* Sub bass: simple sine with a slight high‑pass to tighten the low end */
let sub =
  n("0 ~ 0 0 ~ 0 ~ -3").scale("D:minor").note()
    .s("sine")
    .hpf(30).hpq(0.5)
    .decay(0.4)
    .gain(0.5);

/* Drums */
let kick = s("bd ~ [bd] ~").gain(0.9);
let hats = s("hh*16").gain(0.6);
let clap = s("cp ~ ~ cp").gain(0.8);

/* Combine everything */
stack(pad, fifthDrone, arp, lead80s, popSynth, sub, kick, hats, clap);
```