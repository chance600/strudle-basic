# Strudel Live Set (Built-ins, User D minor)

Paste these blocks into Strudel one section at a time while performing. They mirror the Tidal live set (Intro → Groove A → Groove B → Break → Finale) using built-in-style sources and synths. Stop sound via your Strudel UI controls if needed.

```strudel
/* Intro: space + simple pulse */
let hall = 0.35;
let shine = 0.25;

let introBd = s("bd ~ bd ~").gain(0.9).room(hall).roomsize(3).lpf(2000);
let introSd = s("~ sd").gain(0.8).room(hall).delay(0.25).crush(2);
let introHh = s("hh(5,16)").gain(0.7).hpf(5000).shape(shine).pan(sine.slow(8));

stack(introBd, introSd, introHh);
```

```strudel
/* Groove A: foundation drums + minor motif */
let aBd = s("bd(3,8)").lpf(600).gain(1.0);
let aSd = s("sd(5,8)").room(hall).roomsize(3).gain(0.85);
let aHh = s("hh(11,16)").hpf(4500).shape(0.3).gain(0.75);

let motif = n("0 2 3 5 7 5 3 2").scale("D:minor").note()
  .s("sine")
  .lpf(sine.slow(4).range(800, 2400))
  .room(hall).roomsize(3)
  .gain(0.85);

stack(aBd, aSd, aHh, motif);
```

```strudel
/* Groove B: trap-adjacent swing + pad */
let swing = 1.125;
let bBd = s("bd(3,8,2) bd(1,8)").gain(1.0).shape(0.2);
let bSd = s("sd(3,8) ~ sd(2,8)").room(hall + 0.15).roomsize(3).gain(0.9);
let bHh = s("hh(9,16)").hpf(6000).shape(0.35).fast(swing);

let pad = n("0 3 5 7").scale("D:minor").note()
  .s("sine")
  .decay(0.75)
  .room(hall + 0.2).roomsize(3.2)
  .gain(0.8);

stack(bBd, bSd, bHh, pad);
```

```strudel
/* Break: reduce, widen space */
let brSd = s("sd(1,8)").room(0.6).roomsize(3.5).slow(2).gain(0.7);
let brPad = n("0 ~ 5 ~ 7 ~ 5 ~").scale("D:minor").note()
  .s("sine")
  .room(0.6).roomsize(3.5)
  .gain(0.75);

stack(brSd, brPad);
```

```strudel
/* Finale: energy + variation */
let fBd = s("bd(5,16,2) bd(3,16)").gain(1.0).shape(0.25);
let fSd = s("sd(5,16)").room(hall).roomsize(3).gain(0.9);
let fHats = stack(
  s("hh(13,16)").hpf(5500).shape(0.35),
  s("oh(3,8)").fast(2).gain(0.65).room(0.2)
);

let finaleLead = n("0 2 3 5 7 5 3 2").scale("D:minor").note()
  .s("sine")
  .lpf(sine.fast(2).range(900, 2800))
  .room(0.4).roomsize(2.8)
  .gain(0.9);

stack(fBd, fSd, fHats, finaleLead);
```

Notes
- Use one block at a time during performance; paste and run to transition.
- Adjust `gain`, `room`, and `lpf` live as needed.
- All sources and ops match prior Strudel style used in this project.