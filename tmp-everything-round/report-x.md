# Look 101 again: the second version of the roof fix (code f44028cd)

**Passed.** No mech gets stuck under a roof anymore. One thing got slower: climbing along the arena's dome.

How: as in `report-w.md` (local copy, one window, PC view, my script gives the orders through `MechDrive.step`, the code of e50d3ae3 beside it in the same match). Metal roof of 800 studs, about 320 over the ground. "Falling" and "rising" mean 0.15 studs for each stud ahead (8.5 degrees). Jump held. Full speed and lift: thrusters 205 and 139, rotors 220 and 112, wings 288 and 102. One run each, the flat roof from a standstill twice. All readings are in `lines-x.txt`.

"80% after" counts from setting off, or from the first reading at the roof when it comes in at full speed. "Light" is the share of frames with the light push while at the roof.

| Mech | Roof, start | New: 80% after | New: slowest, last | New: light | Before | Better for a player |
|---|---|---|---|---|---|---|
| thrusters | falling, standstill | 2 s | 25%, 100% | 98% | stuck for 12 s | **new** |
| thrusters | falling, full speed | 1.5 s | 56%, 100% | 91% | stuck | **new** |
| thrusters | flat, standstill | 1.5 and 1.5 s | 30%, 100% | 100% | 8 and 1.5 s | **new** |
| thrusters | flat, full speed | 1 s | 80%, 100% | 97% | drops to 50% | **new** |
| thrusters | rising, standstill | 1.5 s | 33%, 100% | 100% | 3 s | **new** |
| thrusters | rising, full speed | at once | 94%, 100% | 98% | at once, 92% | same |
| rotors | falling, standstill | 2 s | 24%, 100% | 93% | stuck for 12 s | **new** |
| rotors | falling, full speed | 2 s | 54%, 98% | 78% | stuck | **new** |
| rotors | flat, standstill | 1.5 and 1.5 s | 27%, 100% | 100% | 1.5 and 1.5 s | same |
| rotors | flat, full speed | at once | 85%, 100% | 87% | drops to 64% | **new** |
| rotors | rising, standstill | 1.5 s | 32%, 100% | 100% | 3 s | **new** |
| rotors | rising, full speed | at once | 100%, 100% | 92% | at once, 99% | same |
| wings | falling, standstill | 2.5 s | 17%, 100% | 95% | stuck for 12 s | **new** |
| wings | falling, full speed | 1 s | 66%, 100% | 84% | stuck | **new** |
| wings | flat, standstill | 2 and 2 s | 22%, 100% | 100% | 2 and 2 s | same |
| wings | flat, full speed | at once | 90%, 100% | 80% | drops to 79% | **new** |

The height under the flat roof changes by 1.06 studs at most between two readings, once the mech is up there.

**Past the edge:** half the lift after 0.00 to 0.31 s, all of it after 0.10 to 0.46 s. The code before, where it got out: all of it after 0.12 to 0.33 s. So the new code is up to 0.15 s later, and well inside the 0.8 s.

**The arena's dome (49 degrees), thrusters, along it at full speed:**

| | Speed | Climbs while pressed on it |
|---|---|---|
| new | 88% at the slowest, then 101% | slows from 112 to 18 studs a second within 1.5 s |
| before | 82% at the slowest, then 93% | 127 to 139 studs a second |

Better for a player: new for speed, before for height. A mech that follows the dome with jump held slides up more slowly now. From a standstill the new code is over 80% after 1 s, the code before after 1.5 s, but that one was already at the highest place a mech can fly, so the two can't be compared.

**In the open, once each:**

| Mech | Fastest rise, before and new | Risen in 3 s, before and new | Drift after letting go | Held height |
|---|---|---|---|---|
| thrusters | 138.89, 138.89 | (278), 410.38 | 18.51, 18.51 | doesn't move |
| rotors | 111.94, 111.94 | 322.95, 322.95 | 11.85, 11.85 | doesn't move |
| wings | 101.63, 101.63 | 294.50, 295.36 | 9.70, 9.70 | doesn't move |

All the same for a player. The 278 isn't a real number: that run came right after the roofs, and the mech was still in the air when it began. In `report-w.md` the code before rose 413.07 and 412.69, so the new one is within 1%.

**Picture:** `e372`, the wings under the falling roof with the new code, 2 s after setting off.

**Not done:** wings under a rising roof, rotors and wings under the dome, a slower computer or a phone, other roof angles than 8.5 and 49 degrees.

Red errors in the log: 0. Free memory: 28.3 GB before, 17.2 GB with the window open, 31.4 GB after.
