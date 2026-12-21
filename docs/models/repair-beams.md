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
| Field Medic, `MilitaryRepairBeam` | Pulse | Bottles in a rack on both sides with hoses to the tank, and a rolled stretcher on the roof | A lamp behind bars, under the tank | 13,798 | 9,938 |
| Blacksmith, `SiegeRepairBeam` | Surge | An anvil on the roof and a hammer on both sides | The fire in the throat of the trumpet and under the coil | 11,528 | 7,028 |
| Lifeline, `WarlordRepairBeam` | Long beam | A winch on the roof, spikes around the breech and a grappling hook under the rod | The cord, soft green: on the winch and in five turns around the rod | 16,170 | 12,854 |
| Heart of the Mountain, `ColossusRepairBeam` | Plain | Cliffs of cast blocks in steps, tied with bands | A rough crystal in the fork and smaller ones on the roof, deep rose | 10,588 | 8,000 |
| Phoenix Thread, `CataclysmRepairBeam` | Long beam | Burnt feathers in a fan behind, with the head of the bird on the roof and three claws below | Nine threads between the rings, and the eyes, ember orange | 13,258 | 11,538 |
| Last Rites, `ExtinctionRepairBeam` | Plain | A coffin for a breech with a figure on the lid, candles, a closed bud of bone in the fork | The wick of the lantern under the coil, blue-white | 16,244 | 12,952 |
| Aqua Vitae, `GodRepairBeam` | Pulse | A copper pot still: onion pot over a brick firebox on the back, a swan neck into the tank, and a glass spirit safe below. Worn: chipped plates, a welded patch, bare pistons | The spirit in the lower two thirds of the tank, and the spirit safe, mint green | 13,738 | 9,620 |
| Lazarus, `ForbiddenRepairBeam` | Surge | Strips of linen around the coil, bone hands that hold the rim from inside, and a tomb with its stone rolled away | The seams of the linen, a dim off-white | 15,302 | 13,406 |

**Where the personal effects go**, in studs from the pivot (right, up, front):

| Part | Place |
| --- | --- |
| Lifeline | The cord runs around the rod from (0, 1.15, 4.3) to (0, 0.8, 9.2) |
| Heart of the Mountain | The middle of the crystal at (0, 0, 8.4), with a radius of 1.2 |
| Phoenix Thread | The threads lie between 4.1 and 9.75 in front, with a radius of 2.0 that shrinks to 0.35 |
| Last Rites | The wick at (0, −3.2, 5.2) |
| Aqua Vitae | The middle of the tank at (0, 0, 6.3), with a radius of 2.6. The spirit ends 0.8 above the middle. The spirit safe at (0, −3.4, 1.2). Steam leaves the top of the pot at (0, 3.9, −6.3) |
| Lazarus | The linen lies around the coil from 4 to 6.6 in front, with a radius of 3.0 |

**Checked by machine:** the build script, for the size, the meshes and loose pieces.

**Not checked:** `lune run models`, and how they look in Studio.

![The eight repair beams from the front right](repair-beams-quarter.jpg)

![The eight repair beams from the left](repair-beams-left.jpg)

![The eight repair beams from the front](repair-beams-front.jpg)

![The eight repair beams from the back](repair-beams-back.jpg)

**The line-up:** [six of them, a seeker and a flak gun in the same gray](repair-beams-lineup.jpg), in a mixed order. The [key](repair-beams-lineup-key.md) is in its own file.
