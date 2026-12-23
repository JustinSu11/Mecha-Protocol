# Package 72: ram plates and blinks of tier 7 and up

Tested on 2026-12-22 in a local copy: `dev` at d337366a, the real map, daylight, on a PC. 22 models built with 132 meshes, 6 each, no KEPT, no FAILED. **No red script errors.** Eleven old plain models were moved to `OldPartModels.BeforeDefense`; none of them had a Full one.

| Part | Result |
|---|---|
| ColossusRamPlate | **Ok.** |
| CataclysmRamPlate | **Ok.** On top of a mech the glowing crack can't be seen from the side. |
| ExtinctionRamPlate | **Ok.** |
| GodRamPlate | **Ok.** The light arcs are solid. |
| ForbiddenRamPlate | **Ok.** The big arcs are solid. A thin outer arc is a row of dashes. Red light on the block under it. |
| WarlordBlink | **Ok.** Its purple light doesn't cover the part, and only tints the block a little. |
| ColossusBlink | **Ok.** |
| CataclysmBlink | **Ok.** To judge: the swirl in its portal becomes a dark slit on the plain model. Green light on the block, the strongest of these eleven. |
| ExtinctionBlink | **Ok.** Two things to judge: short white needles stick out into the air around it (the `Needle` bands in `RemakeBlinks.luau`), and on the plain model the blue rings in the tunnel turn into one white glow. |
| GodBlink | **Ok.** The doorway glows bright from white to orange, but its edges and the shape stay clear. |
| ForbiddenBlink | **Ok.** The arcs are solid. |

- **Walking and turning:** all eleven stay in place, and nothing comes off. **WarlordShield and ForbiddenShield of package 71** were repeated here and are fine too.
- **Plain models:** the shapes stay the same. No dark slivers seen. Looked at from close up, not from far away.
- **Blinks along a free path:** ExtinctionBlink jumped 218 studs and WarlordBlink 195. Both are the full range that the game gives them.
- **Ram hit:** a mech with GodRamPlate on its front walked into another mech. Both took damage, and the other one was pushed back about 9 studs. The amount of damage was not measured.
- Some Full models took more than a second to load the first time.

Pictures in `studio/`: `<ID>.jpg` (Full, close), `<ID>-on-mech.jpg`, `walking.jpg` (the first four pictures are the two shields), `plain-models.jpg`, `ram-plates-40.jpg` and `blinks-40.jpg` (two moments and the front), `close.jpg`, `ram-hit.jpg`.
