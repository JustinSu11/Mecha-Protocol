# The twelve quadruped legs, each with its own design

Claude rebuilt these on 2026-12-22, after Justin asked for a design of its own for every part of a type ([the rule](../references/mech-look/README.md#twelve-different-designs-in-every-type)). The set before it had one shape in twelve colors. Justin hasn't said yes to the new ones yet, so the old ones are still in the game.

![The twelve legs, Junk at the top left to Forbidden at the bottom right](quadlegs.jpg)

[The same twelve in plain grey](quadlegs-grey.jpg) show that the shape alone tells them apart. These are test renders in Blender. The game draws the flames, sparks, shards and rings from `src/shared/Auras.luau`, so they will look somewhat different there.

What all twelve share: the joints of [the row Justin approved](../references/mech-look/README.md), the black machinery, a heavy lower leg and a broad foot. What differs: the thigh, the shin, and one of six kinds of foot. `DESIGNS` in `models/kit/quadleg.py` says which leg has what. Everything is built at the size of the row and then scaled evenly to 43 / 60 of it. The block is 40 x 43 x 18 studs. IDs, names, styles and stats stay.

| Part | Design | Colors | Set | Triangles | Meshes |
| --- | --- | --- | --- | --- | --- |
| Sawhorse, `JunkQuadLeg` | Two boards that spread toward the ground, with crossbars. One has lost its top | Rust and blue, mismatched | None | 17,486 | 12 |
| Scaffold Leg, `SalvageQuadLeg` | Square sleeves on four bare tubes | Site yellow and bare steel | None | 15,807 | 12 |
| Fire Hydrant, `StreetQuadLeg` | A round barrel with a domed cap over the knee | Hydrant red, pale cap, brass | None | 16,607 | 12 |
| Roadblock, `RiotQuadLeg` | One flat shield, wider than the rest of the leg, on two long runners | Barrier white and orange | None | 14,446 | 12 |
| Gun Emplacement, `MilitaryQuadLeg` | Three sloped skirts over each other, on four spades that dig in | Olive and bone | None | 15,276 | 12 |
| Siege Tower, `SiegeQuadLeg` | Two bare rams between a knee block and one enormous block over the ankle | Slate blue, mud brown and oxblood | None | 13,354 | 12 |
| War Elephant, `WarlordQuadLeg` | A thick round column with a brow over the knee and a wide ear on each side | Near black, red and orange light | Elephant Guard | 16,637 | 12 |
| Hanging Mountain, `ColossusQuadLeg` | All of its weight hangs above the knee, and it ends in a point at the ankle | Mossy green, brass and teal light | Living Mountain | 14,665 | 12 |
| Tectonic Leg, `CataclysmQuadLeg` | Heavy blocks that slid to the left and right of each other | Black basalt and red light | Faultline | 14,307 | 13 |
| Mammoth Leg, `ExtinctionQuadLeg` | Long layers that hang down over each other and get wider toward the ground | Bone, leather brown and ice blue light | Ice Age | 21,478 | 12 |
| Floating Temple, `GodQuadLeg` | The leg of the approved row, unchanged | White, gold and bright blue light | Heaven's Gate | 15,166 | 11 |
| Fifth Horseman, `ForbiddenQuadLeg` | A scythe that sweeps far back over the thigh, and one thin blade in front | Black, bone and green light | Nightmare | 14,648 | 10 |

Together 189,877 triangles in 142 meshes. The designs are Claude's choice.

**Checked:** `lune run models` passes all twelve. Every leg stays inside its block and nothing is loose. The name of each mesh says whether it belongs to the thigh, the shin or the foot.

**Not done:** nobody has seen them in Studio, on a phone or next to 31 other mechs yet.
