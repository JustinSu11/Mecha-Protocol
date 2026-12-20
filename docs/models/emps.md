# Eight EMPs

Claude made these on 2026-12-20 for D70 of the [handoff](../HANDOFF.md), from the shared kit. Nobody has seen them in Studio. The spec is in words, because Claude can't make reference images here. The shapes and the exact glow colors are Claude's choice.

**Size:** 14 wide, 14 high and 14 deep, with the pivot in the middle and the pad on the bottom. The foot is the flat one with eight sides from the [blinks](blinks.md).

An EMP goes off in every direction. So each one is round, looks nearly the same from all sides, and has no barrel and no front that covers anything:

| Style | What shows it |
| --- | --- |
| Plain | A dome on six posts with a spike on top, and coils inside |
| Wide pulse | A wide, flat dish with an emitter in its middle |
| Long jam | A tall tower of nine windings with a thick ring on top |
| Fast cycle | A small dome between eight capacitors |

**Shared meshes:** the two of one style have the same `Secondary` and the same `Hardware`. `models/kit/emp.py` has the four styles.

| Part | Style | What tells it apart | Glow | Triangles | Without `Detail` |
| --- | --- | --- | --- | --- | --- |
| Jammer, `MilitaryEmp` | Wide pulse | A field radio with whip antennas around the dish, dials on the front and a drum of cable on the back | The needles of the two dials | 10,702 | 8,616 |
| Bell Ringer, `SiegeEmp` | Fast cycle | The dome is a bell in a heavy yoke, with a wheel for the rope and two hammers that are drawn back | Four lamps on the capacitors next to the hammers | 12,532 | 11,458 |
| Silencer, `WarlordEmp` | Long jam | A quilted sleeve around the tower, strapped shut and open on two sides, with daggers that pin it to the foot | Six seams of the sleeve, indigo | 14,306 | 14,306 |
| Thunderstone, `ColossusEmp` | Plain | A circle of standing stones carries the dome, with a wedge of flint under it | One vein on the front and one on the back of the flint, white-blue | 8,701 | 8,125 |
| Solar Flare, `CataclysmEmp` | Fast cycle | A disc of hot coal with a bright rim, and flares that loop up from it | The disc between the plates of coal, orange | 15,940 | 15,252 |
| Dead Air, `ExtinctionEmp` | Wide pulse | Claws of bone hold the dish, with the rabbit ears of an old screen on the emitter | The static: loose flakes in the dish, dull gray | 15,286 | 13,770 |
| Hush, `GodEmp` | Plain | A closed veil hangs from the dome, open only at the front, where a hand of marble raises one finger | The finger, ivory | 22,682 | 22,682 |
| Heat Death, `ForbiddenEmp` | Long jam | Charred slabs around the foot, and two broken orbits with dead worlds on them | The gaps between the windings: dull red and wide at the foot, thin halfway up, nothing at the top | 14,002 | 14,002 |

**Where the personal effects go**, in studs from the pivot (right, up, front):

| Part | Place |
| --- | --- |
| Silencer | The six seams run from 4.3 below the middle to 3.8 above it, with a radius of 3.5 that shrinks to 2.95 |
| Thunderstone | The flint stands around (0, −1.5, 0), with a radius of 2.5. It ends 1.5 above the middle, and the dome starts above it |
| Solar Flare | The disc at (0, 3.1, 0), with a radius of 3.4. The flares reach 6.9 |
| Dead Air | The dish between a radius of 2.2 and 5.5. It is open to the top |
| Hush | The finger from (−0.55, −3.15, 4.6) to (−0.55, 0.9, 4.7). The space behind it under the dome is free |
| Heat Death | The gaps between 3.4 below the middle and 0.7 above it, with a radius of 3.0 that shrinks to 2.0 |

**Checked by machine:** the build script, for the size, the meshes and loose pieces.

**Not checked:** `lune run models`, and how they look in Studio.

![The eight EMPs from the front right](emps-quarter.jpg)

![The eight EMPs from the left](emps-left.jpg)

![The eight EMPs from the front](emps-front.jpg)

![The eight EMPs from the back](emps-back.jpg)

**The line-up:** [six of them and two shields in the same gray](emps-lineup.jpg), in a mixed order. The [key](emps-lineup-key.md) is in its own file.
