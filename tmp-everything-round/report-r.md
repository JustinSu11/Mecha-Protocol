# Section P, second round on the PC

2026-12-27, 10:30 to 11:03 UTC. Local copy only (`everything-p.rbxl`), code 6c700d45. Nothing uploaded, saved online or published. Script input only.
Free memory: 25.5 GB before opening, 12 to 14 GB in Play. **No red errors.** The only repeated yellow warning is the weekly reward lookup, because a local copy has no data stores.

## Findings

**1. Lifts came up beside the prepared places, one on the fallen giant (e303, e305, e315). Fixed in b5bdc586, not looked at again yet.**
- A player sees a black box of 308 x 448 studs hanging beside the giant's head. It is the shaft of a rival's lift, which came up at height 776. Only 5 of the 16 lifts stood on marked places.
- Cause: the search asked for 32 good places, one for each lift on the map, and one of the 32 never passes. So it always added random ones. Run in Edit: asked for 32, it finds 31 marked and 83 to 86 random places, 2 to 5 of them 374 to 750 studs up. Asked for 31, only the 31 marked ones.
- The place that never passes is 18,800 / 2,400. With a probe of 380 x 300 x 380 studs, `GetPartsInPart` returns nothing there, and `GetPartBoundsInBox` returns Boulder5. So only the boulder's box reaches in, not its shape. The other 31 places return nothing in either query. Lift frames, pads and shafts were left out of the lists. The frame there is free (e316).

**2. A boulder hangs over the ground (e313).** Boulder6 at about 20,581 / 530 / -2,684, 159 x 99 x 109 studs, stands alone on an open slope, with no cliff within about 200 studs. Its low side hangs up to 37.5 studs over the sand. The other high boulders I looked at stand at cliffs. I didn't look at every one.

**3. Graphics level 1: the middle of the fallen giant looks crumpled from about 1,000 studs away** (top of e309). Dark, folded triangles, the simple copy for weak devices. At level 4 (e311) and 21 (e312) it looks right. See it again: level 1, from the lift at 17,500 / 1,500, look at the giant.

**Small:** in the builder the list of missing parts starts at y 90 and YOUR MECH beside it at y 98 (e295).

## Looks

| Look | Result |
|---|---|
| 84 far mechs | Passed. Level 1: four legs at about 600 and 1,000 studs (e307), spider at 1,000 (e310), `hugegun` at 650 standing and walking (e309). Level 21: `hugegun` at 500 standing (e308) and walking, no dark bars |
| 86 | `hugegun`'s thrusters point sideways, so Space doesn't lift it. `bigThruster`, 111 studs high, flies (e302). The ability dial shows CLOAK, fades the mech and counts down (e303). **Not seen: watching rivals after the own mech is destroyed.** With only bots left, the match ends at once, as the code says. It needs a second player |
| 90 lifts on wheels | Passed on the places 17,700/3,200 (e298, e299), 17,500/1,500, 14,000/2,500 (e300) and 18,300/-3,200. The first and the last with a mech on wheels |
| 91 signs, PC | Passed. One slow turn with one kind of weapon: 2,402 frames, at most 4 signs, never closer than 228 pixels to the crosshair, three overlaps of a single frame each. One turn aiming 28 degrees up with six kinds: 1,797 frames, no overlap, never closer than 72 pixels. Every sign goes and comes once (e304, e305). Measured by numbers, because Studio's picture tool leaves these signs out. For the pictures I changed a setting, so beams cut through some signs there. That isn't in the game |
| 92 yard after a match | Passed (e306) |
| 94 | Signs top left: passed, same turns. The giant walks over a loose boulder of 26 studs without tipping (e314). Boulders: finding 2 |
| 95 no legs | Passed. A bot with all legs shot off falls and lies still (e291, e292), the lowest block over the ground. Own mech the same: lowest block 1 stud over the lift's frame, camera above the ground (e293, e294) |
| 96 missing parts, PC | Passed: list shows, goes with PARTS and with PAINT, comes back (e295 to e297) |
| 97 ground on the way, PC | Passed for the part I drove: from the lift to 17,804/-3,041, 18,425/-1,156 and 15,827/838, ground whole in every picture (e288 to e290). I passed about 250 studs beside the place of e287, and got stuck under the giant's ribs, so the far west isn't driven |

**The picture 99206558941923:** nothing uses it now. 311,204 things in the place looked at, no hit, also none in the older files or in the running game. The only warnings are from 09:10 UTC, during the build. So I suspect a piece that the build replaced, but I can't name it.

The plates and the sand on the lift places show their pictures in Play (e276 to e278, e300).

## Matches

Six. Two ran the full 5 minutes, one ended after 242 s. The other three ended early because my own mech was destroyed, two of them by my script.
