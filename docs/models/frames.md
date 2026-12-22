# The twelve body blocks, in the new look

Justin decided on 2026-12-22 that cubes and frames are the armor, as in Robocraft, and that all the parts follow the direction of [the approved legs](../references/mech-look/README.md). So Claude rebuilt the twelve frames. Later that day Justin took the rarity off all body blocks. The twelve are now free looks of [the big block](../DESIGN.md#builder-and-validity-rules) with the same numbers, and they keep their IDs, names and sizes.

![The twelve blocks alone, stacked into a body, and Warlord on a mech](frames.jpg)

![The same twelve in one gray](frames-grey.jpg)

**How they are made.** `models/kit/hull.py` starts from the full cube and cuts it into armor shells with planes, over a black core. So every block keeps the outline of a cube, and two blocks side by side always meet. Bare metal chips show the wear.

**The grade** changes the wear and the light: many chips on Junk, fewer up to Siege, glowing seams from Warlord, and plates that stand off a bright core from Extinction. The glow has the color of the set the block was in. Frames have no flames of their own (Claude's choice), because a body has many of them and only six parts on a mech can burn at once.

**What Justin said.** Justin saw Junk, Military, Warlord and God first, and didn't like Warlord: its flared layers looked like a pagoda when stacked. Warlord is now a solid block with straight sides, and none of the others has stacked layers.

| Part | Design | Glow |
| --- | --- | --- |
| Scrap Frame, `JunkFrame` | Panels of three wrecks, and one missing | None |
| Patched Frame, `SalvageFrame` | A shell cut slantwise, with a gray sheet welded on each side | None |
| Roll Cage, `StreetFrame` | Thick bars around set-back panels | None |
| Barricade Frame, `RiotFrame` | One slanted orange stripe across each side | None |
| Steel Core, `MilitaryFrame` | Two clean shells around a black belt | Small lights |
| Bunker Block, `SiegeFrame` | Four corner towers, and a slit in each wall | The slits |
| Iron Throne, `WarlordFrame` | A dark keystone driven into each red side | Seams |
| Colossus Core, `ColossusFrame` | Eight stones locked by bronze diamonds | Seams |
| Faultline Frame, `CataclysmFrame` | One basalt block, broken along three faults | Cracks |
| Fossil Frame, `ExtinctionFrame` | Bone ribs side by side | Between the ribs |
| Halo Frame, `GodFrame` | Domed plates and golden corners around a core of light | The whole core |
| Null Frame, `ForbiddenFrame` | An opening on each side, with only light inside | The whole core |

`lune run models`: all twelve pass, with 1,543 to 4,876 triangles and 2 to 5 meshes each.
