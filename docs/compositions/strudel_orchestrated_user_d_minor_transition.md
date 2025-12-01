# Orchestrated Strudel Set: User D minor (Transition Variant)

Provenance: Authentically derived; transitions refined deterministically.

````strudel
/* Section: intro — 8 bars */
let pad =
  note("<[d3 f3 a3] [bb2 d3 f3] [f2 a2 c3] [c3 e3 g3]>*2")
  .s("sine")
  .room(0.6)
  .roomsize(4)
  .spread(sine.slow(8))
  .lpf(1200)
  .lpq(0.8)
  .decay(1.5)
  .gain(sine.slow(16).range(0.24, 0.34));

let fifthDrone =
  stack(
    n("0").scale("D:minor").note().s("triangle").slow(4).gain(0.25),
    n("0").add(7).scale("D:minor").note().s("triangle").slow(4).gain(0.18)
  )
  .room(0.3)
  .roomsize(3);

/* Section: transition — 8 bars */
/* LPF ride on lead; pan choreography on hats */
let leadRide =
  n("0 2 4 7 9 7 4 2").scale("D:minor").note()
  .s("sine")
  .delay(0.375)
  .lpf(sine.slow(8).range(1600, 2600))
  .lpq(1.2)
  .gain(0.27);

let hatsMove =
  s("hh*16")
  .swing(0.58)
  .pan(sine.slow(12))
  .gain(0.58);

/* Section: build — 16 bars */
let arp =
  n("0 2 4 7 9 7 4 2").scale("D:minor").note()
  .s("sine")
  .fast(2)
  .pan(sine.slow(8))
  .lpf(sine.slow(4).range(800, 4000))
  .gain(0.25);

let popSynth =
  n("0 0 7 7 9 9 7 ~").scale("D:minor").note()
  .s("sine")
  .coarse(4)
  .crush(6)
  .fast(2)
  .spread(sine.slow(12))
  .gain(0.22);

let sub =
  n("0 ~ 0 0 ~ 0 ~ -3").scale("D:minor").note()
  .s("sine")
  .hpf(30)
  .hpq(0.5)
  .decay(0.4)
  .gain(0.5);

let kick =
  s("bd ~ [bd] ~")
  .euclid(3, 8)
  .gain(0.85);

let clap =
  s("cp ~ ~ cp")
  .euclid(2, 8)
  .gain(0.75);

/* Combine */
stack(pad, fifthDrone, leadRide, hatsMove, arp, popSynth, sub, kick, clap);
````