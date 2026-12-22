# The twelve quadruped legs, in the new look

Claude rebuilt these on 2026-12-22 from the shapes of [the row Justin approved](../references/mech-look/README.md). Justin turned down a first set the same day, because it didn't look like that row: the leg was squeezed into a narrow block, and saws, tusks and columns were added to it.

![The twelve legs, Junk at the top left to Forbidden at the bottom right](quadlegs.jpg)

The flames, sparks, shards and rings in this picture are rendered in Blender. The game draws its own from `src/shared/Auras.luau`.

**One shape.** `models/kit/quadleg.py` holds the leg of the row, scaled evenly to 43 / 60 of its size. Its block is 40 x 43 x 18 studs. Only the colors, the wear, the cuts and the glow differ from leg to leg. IDs, names, styles and stats stay. The colors of the eight legs that weren't in the row are Claude's choice.

| Part | Colors | Glow | Triangles | Meshes |
| --- | --- | --- | --- | --- |
| Sawhorse, `JunkQuadLeg` | Rust and blue, mismatched, with a missing piece | None | 15,915 | 11 |
| Scaffold Leg, `SalvageQuadLeg` | Site yellow and bare steel | None | 14,967 | 11 |
| Fire Hydrant, `StreetQuadLeg` | Hydrant red, pale plate, brass | None | 14,524 | 11 |
| Roadblock, `RiotQuadLeg` | Barrier white and orange | None | 14,107 | 11 |
| Gun Emplacement, `MilitaryQuadLeg` | Olive and bone | None | 13,757 | 11 |
| Siege Tower, `SiegeQuadLeg` | Slate blue and oxblood | None | 13,539 | 11 |
| War Elephant, `WarlordQuadLeg` | Near black and red | Orange seams | 15,055 | 12 |
| Hanging Mountain, `ColossusQuadLeg` | Mossy green and brass | Teal seams | 15,016 | 12 |
| Tectonic Leg, `CataclysmQuadLeg` | Black and ash brown | Red seams | 14,966 | 12 |
| Mammoth Leg, `ExtinctionQuadLeg` | Bone and leather brown | Ice blue core | 15,166 | 11 |
| Floating Temple, `GodQuadLeg` | White and gold | Bright blue core | 15,166 | 11 |
| Fifth Horseman, `ForbiddenQuadLeg` | Black and dark red | Pale green core | 15,166 | 11 |

Together 177,344 triangles. A leg may have 15 meshes.

**Checked:** `lune run models` passes all twelve. Every leg stays inside its block, nothing is loose, and all 135 meshes bend with the piece they were built for, sorted with `LegSkin.pieceAt`.

**Not done:** nobody has seen them in Studio, on a phone or next to 31 other mechs yet.
