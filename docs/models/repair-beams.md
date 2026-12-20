# Eight repair beams

Claude made these on 2026-12-20 for D70 of the [handoff](../HANDOFF.md), from the shared kit. Nobody has seen them in Studio. The spec is in words, because Claude can't make reference images here. The shapes and the exact glow colors are Claude's choice.

**Size:** 8 wide, 8 high and 20 deep, with the pivot in the middle. The bearing on the left, the clutch on the right and the frame are the same as on the [seekers](seekers.md). The emitter ends 10 studs in front of the pivot.

None of them has a barrel, so that nobody takes one for a gun:

| Style | What shows it |
| --- | --- |
| Plain | A coil and a fork of three prongs, with a core between them |
| Long beam | A long rod through three rings that get smaller to the front |
| Surge | Three thick windings and a wide trumpet with a grate in it |
| Pulse | A round tank in hoops, with a short nozzle that three ribs and a bead close |

**Shared meshes:** the two of one style have the same `Secondary` and the same `Hardware`. `models/kit/mender.py` has the four styles.

| Part | Style | What tells it apart | Glow | Triangles | Without `Detail` |
| --- | --- | --- | --- | --- | --- |
| Field Medic, `MilitaryRepairBeam` | Pulse | Bottles in a rack on both sides with hoses to the tank, and a rolled stretcher on the roof | A lamp behind bars, under the tank | 13,466 | 9,720 |
| Blacksmith, `SiegeRepairBeam` | Surge | An anvil on the roof and a hammer on both sides | The fire in the throat of the trumpet and under the coil | 11,156 | 6,880 |
| Lifeline, `WarlordRepairBeam` | Long beam | A winch on the roof, spikes around the breech and a grappling hook under the rod | The cord, soft green: on the winch and in five turns around the rod | 15,686 | 12,456 |
| Heart of the Mountain, `ColossusRepairBeam` | Plain | Cliffs of cast blocks in steps, tied with bands | A rough crystal in the fork and smaller ones on the roof, deep rose | 10,288 | 7,824 |
| Phoenix Thread, `CataclysmRepairBeam` | Long beam | Burnt feathers in a fan behind, with the head of the bird on the roof and three claws below | Nine threads between the rings, and the eyes, ember orange | 12,766 | 11,046 |
| Last Rites, `ExtinctionRepairBeam` | Plain | A coffin for a breech with a figure on the lid, candles, a closed bud of bone in the fork | The wick of the lantern under the coil, blue-white | 15,650 | 12,480 |
| Miracle, `GodRepairBeam` | Pulse | Two hands of marble that carry the tank, below a halo | The water in the lower two thirds of the tank, with a drop that rises from it | 17,400 | 13,888 |
| Lazarus, `ForbiddenRepairBeam` | Surge | Strips of linen around the coil, bone hands that hold the rim from inside, and a tomb with its stone rolled away | The seams of the linen, a dim off-white | 14,840 | 12,982 |

**Where the personal effects go**, in studs from the pivot (right, up, front):

| Part | Place |
| --- | --- |
| Lifeline | The cord runs around the rod from (0, 1.15, 4.3) to (0, 0.8, 9.2) |
| Heart of the Mountain | The middle of the crystal at (0, 0, 8.4), with a radius of 1.2 |
| Phoenix Thread | The threads lie between 4.1 and 9.75 in front, with a radius of 2.0 that shrinks to 0.35 |
| Last Rites | The wick at (0, −3.2, 5.2) |
| Miracle | The middle of the tank at (0, 0, 6.3), with a radius of 2.6. The water ends 0.8 above the middle |
| Lazarus | The linen lies around the coil from 4 to 6.6 in front, with a radius of 3.0 |

**Checked by machine:** the build script, for the size, the meshes and loose pieces.

**Not checked:** `lune run models`, and how they look in Studio.

![The eight repair beams from the front right](repair-beams-quarter.jpg)

![The eight repair beams from the left](repair-beams-left.jpg)

![The eight repair beams from the front](repair-beams-front.jpg)

![The eight repair beams from the back](repair-beams-back.jpg)

**The line-up:** [six of them, a seeker and a flak gun in the same gray](repair-beams-lineup.jpg), in a mixed order. The [key](repair-beams-lineup-key.md) is in its own file.
