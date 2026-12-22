# The twelve quadruped legs, each with its own design

Claude rebuilt these on 2026-12-22, after Justin asked for a design of its own for every part of a type ([the rule](../references/mech-look/README.md#twelve-different-designs-in-every-type)). The set before it had one shape in twelve colors. Justin said they are fine and asked for one change: a pointed foot, like on the spider legs, instead of the broad one. That change is in here. They aren't uploaded yet.

![The twelve legs, Junk at the top left to Forbidden at the bottom right](quadlegs.jpg)

[The same twelve in plain grey](quadlegs-grey.jpg) show that the shape alone tells them apart. These are test renders in Blender. The game draws the flames, sparks, shards and rings from `src/shared/Auras.luau`, so they will look somewhat different there.

What all twelve share: the joints of [the row Justin approved](../references/mech-look/README.md), the black machinery, a heavy lower leg and one sharp point as the foot. What differs: the thigh, the shin, and one of five kinds of point. Three are those of the spider legs, half again as large, and the spike and the spear head are new. `DESIGNS` in `models/kit/quadleg.py` says which leg has what. Everything is built at the size of the row and then scaled evenly to 43 / 60 of it. The block is 40 x 43 x 18 studs. IDs, names, styles and stats stay.

| Part | Design | Colors | Set | Triangles | Meshes |
| --- | --- | --- | --- | --- | --- |
| Sawhorse, `JunkQuadLeg` | Two boards that spread toward the ground, with crossbars. One has lost its top | Rust and blue, mismatched | None | 19,880 | 13 |
| Scaffold Leg, `SalvageQuadLeg` | Square sleeves on four bare tubes | Site yellow and bare steel | None | 16,321 | 13 |
| Fire Hydrant, `StreetQuadLeg` | A round barrel with a domed cap over the knee | Hydrant red, pale cap, brass | None | 18,214 | 13 |
| Roadblock, `RiotQuadLeg` | One flat shield, wider than the rest of the leg | Barrier white and orange | None | 15,255 | 13 |
| Gun Emplacement, `MilitaryQuadLeg` | Three sloped skirts over each other | Olive and bone | None | 14,296 | 13 |
| Siege Tower, `SiegeQuadLeg` | Two bare rams between a knee block and one enormous block over the ankle | Slate blue, mud brown and oxblood | None | 15,501 | 13 |
| War Elephant, `WarlordQuadLeg` | A thick round column with a brow over the knee and a wide ear on each side | Near black, red and orange light | Elephant Guard | 14,987 | 12 |
| Hanging Mountain, `ColossusQuadLeg` | All of its weight hangs above the knee, and it ends in a point at the ankle | Mossy green, brass and teal light | Living Mountain | 15,969 | 13 |
| Tectonic Leg, `CataclysmQuadLeg` | Heavy blocks that slid to the left and right of each other | Black basalt and red light | Faultline | 15,122 | 14 |
| Mammoth Leg, `ExtinctionQuadLeg` | Long layers that hang down over each other and get wider toward the ground | Bone, leather brown and ice blue light | Ice Age | 19,906 | 13 |
| Floating Temple, `GodQuadLeg` | The leg of the approved row, on a point | White, gold and bright blue light | Heaven's Gate | 17,618 | 13 |
| Fifth Horseman, `ForbiddenQuadLeg` | A scythe that sweeps far back over the thigh, and one thin blade in front | Black, bone and green light | Nightmare | 16,001 | 12 |

Together 199,070 triangles in 155 meshes. The designs are Claude's choice.

**Checked:** `lune run models` passes all twelve. Every leg stays inside its block and nothing is loose. The name of each mesh says whether it belongs to the thigh, the shin or the foot.

**Not done:** nobody has seen them in Studio, on a phone or next to 31 other mechs yet.
