# Eight shields

Claude made these on 2026-12-20 for D70 of the [handoff](../HANDOFF.md), from the shared kit. Nobody has seen them in Studio. The spec is in words, because Claude can't make reference images here. The shapes and the exact glow colors are Claude's choice.

**Size:** 14 x 14 x 14 studs. The mount is the pad in the middle of the bottom, and the emitter looks to the front.

**Shared meshes:** all eight have the same `Secondary` and the same `Hardware`: the pad, a round foot with four braces and a collar. So they have 43 meshes, of which 29 are different. Five of those are lights. `base()` in `models/kit/dish.py` makes the shared part, so don't add anything else to those two channels. `piston()` puts metal into `Hardware`: use `strut()` from the same file on a shield.

| Part | Style | What tells it apart | Glow | Triangles | Without `Detail` |
| --- | --- | --- | --- | --- | --- |
| Microwave, `JunkShield` | Shield | A microwave oven with a heavy door and a coil behind two bars, and its turntable as an antenna on top | None | 6,798 | 4,190 |
| Satellite Dish, `SalvageShield` | Light | A small dish of seven leaves with a hole where the eighth was, and a tin can as its feed | None | 7,406 | 6,332 |
| Subwoofer, `StreetShield` | Second wind | A speaker cabinet with one huge cone, and a second speaker folded flat on its back | None | 7,010 | 4,950 |
| Riot Screen, `RiotShield` | Big | A curved wall of five riot shields with barred windows, in front of a generator | A round light behind bars | 8,856 | 4,878 |
| Radar Dome, `MilitaryShield` | Light | Half a dome of struts, open at the front, with a small radar inside | A lamp behind bars | 5,080 | 5,026 |
| Rampart, `SiegeShield` | Big | A dish of eight armored leaves with battlements on its rim, on two buttresses | A furnace behind a grate | 8,380 | 6,550 |
| Sanctuary, `GodShield` | Shield | A rose window in marble between two pinnacles | Twelve panes and the middle of the rose, pale blue | 8,002 | 8,002 |
| Untouchable, `ForbiddenShield` | Light | A smooth silver lens, held by claws of bone in a broken ring of slate | The lens | 8,459 | 8,459 |

**Where the personal effects go**, in studs from the pivot (right, up, front):

| Part | Place |
| --- | --- |
| Sanctuary | The middle of the rose is (0, 1.95, 0). It can be seen from the front and the back. The panes go from 1.35 to 3.95 studs from the middle. They are one mesh, so they can only turn together |
| Untouchable | The middle of the lens is about (0, 1.0, 0.5), its radius is 3.5, and it looks 7 degrees up. Its front stands out 1.3 and its back 1.1. The cracks are not in the model: they belong to the effect |

**Checked by machine:** the build script, for the size, the meshes and loose pieces.

**Not checked:** `lune run models`, and how they look in Studio.

![The eight shields from the front right](shields-quarter.jpg)

![The eight shields from the left](shields-left.jpg)

![The eight shields from the front](shields-front.jpg)

![The eight shields from the back](shields-back.jpg)

**The line-up:** [the eight in the same gray](shields-lineup.jpg), in a mixed order. The [key](shields-lineup-key.md) is in its own file.
