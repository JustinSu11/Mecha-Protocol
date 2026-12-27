# Look 101: a flyer under a sloped and a flat roof (code 9e2d72d6)

**Not passed.** Under a roof that falls ahead, a flyer still gets stuck. In the open nothing changed.

How: a local copy, one window, PC view. My script gave the mech its orders through `MechDrive.step`, not through keys. The code before the fix (`MechDrive.luau` and `Flight.luau` of e50d3ae3) was in the same file as a second module, so both flew the same mech in the same match. The roof was an anchored metal part, its underside about 320 studs over the ground, 800 studs long. "Falls" and "rises" mean 0.15 studs for each stud ahead (8.5 degrees). Jump was held, one reading each half second. Mechs: smallThruster (full speed 205, lift 139), twoRotor (220, 112), smallPlane (288, 102). All readings are in `lines-w.txt`.

| Look | Result |
|---|---|
| (a) arena's dome, 49 degrees, along it at full speed | passed: never under 198 of 205. The code before: never under 188 |
| (a) flat roof, thrusters | **failed**, see below |
| (a) falling roof, thrusters and rotors | **failed: stuck**, in both versions |
| (a) rising roof | coming in at full speed it stays at 94% or more, both versions |
| (a) height changes by less than 2 studs under a flat roof | passed, 0.4 at most in the runs with the long roof, 1.95 in the first one |
| (b) rises again past the edge | passed, over 100 studs a second after 0.10 to 0.29 s |
| (c) open air, thrusters, rotors, wings, twice each | passed, see below |

## Under the roof, new code against the code before

| Roof | Mech | Start | New | Before |
|---|---|---|---|---|
| flat | thrusters | standstill | over 80% after 5 s | after 1.5 s, then slows to 172 |
| flat | thrusters | full speed | drops to 150 (73%), back at 205 after 3 s | drops to 148 and on down to 101 (49%) |
| falling | thrusters | standstill | **0 to 8 studs a second for 12 s** | 0 to 2 |
| falling | thrusters | full speed | **stuck after 4 s**, about 440 studs along the roof | stuck after 2 s |
| flat | rotors | full speed | drops to 173 and on down to 139 (63%) | the same, 142 |
| falling | rotors | standstill | **1 to 8 studs a second for 12 s** | 4 to 7 |
| falling | rotors | full speed | **stuck after 2.5 s** | stuck after 2 s |
| rising | both | standstill | over 80% after 2 to 2.5 s | after 3 s |

A standing start under a flat roof varied: in two other runs the thruster mech needed 2 s, or had only 160 of 205 after 4 s.

**What a player sees:** holding jump and forward under a ceiling that gets lower, the mech stops and shakes there. Letting go of jump was not tried under the roof. Picture `e371`: the rotor mech stuck under the falling roof.

**To see it again:** in Play, an anchored part of 600 x 20 x 800 studs, its underside 320 over the ground, tilted 8.5 degrees so that it gets lower ahead. Fly up to it with smallThruster and hold jump and forward.

## Why

`roofStep` calls a mech stopped when its vertical speed changes by less than `PRESS * ROOF_SHARE * 0.05`, about 1.1 studs a second. Pressed on a real roof, the vertical speed jumps by about 6 to 7 from one frame to the next (for example -1.7, 4.9, -1.7, 4.9), without the mech getting higher. So it mostly doesn't count as stopped, and the full push of 400 over gravity stays on instead of 30. Counted per frame while at the roof:

| Roof | Start | Full push | Light push |
|---|---|---|---|
| flat | standstill | 81% | 19% |
| flat | full speed | 90% | 10% |
| falling | standstill | 73% | 27% |
| falling | full speed | 88% | 12% |

The code before had the full push in 99 to 100% of the frames. The roof in `tests/mechDrive.luau` takes the speed away without this shaking, so the test passes. A test with a vertical speed that jumps by 7 every frame should fail with this code.

An idea, not tried: compare how much height the mech really won over about 0.2 s with what the lift would give, instead of the speed at two moments.

## (c) In the open, twice each

| Mech | Fastest rise, before and new | Risen in 3 s, before | New | Drift after letting go | Held height moves |
|---|---|---|---|---|---|
| thrusters | 138.89, 138.89 | 413.07, 412.69 | 410.85, 413.07 | 18.51, 18.51 | 0.00 |
| rotors | 111.94, 111.94 | 321.08, 322.95 | 322.95, 321.08 | 11.85, 11.85 | 0.00 |
| wings | 101.63, 101.63 | 294.50, 292.80 | 295.16, 292.80 | 9.70, 9.70 | 0.00 |

All landed and stood still. The rise speed is the same, and the height won differs by less than 1%.

## Not counted, not done

- The first `dome` run (scenery stopped the mech, not the dome) and the first `tilt` and `open` runs in `lines-w.txt`: my script flew over the roof, or two tests ran at once.
- In that first `dome` run the mech was slow for 4 s (60 to 150) under some solid scenery at the arena's edge. I flew there again and didn't find the spot.
- Wings under a roof, and the way back from a dead end under a roof.

Red errors in the log: 0. Free memory: 28 GB before, 14.8 GB with the window open, 28.1 GB after.
