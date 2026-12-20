# Six CPUs and six frames

Claude made these on 2026-12-20 for D70 of the [handoff](../HANDOFF.md), from the shared kit. Nobody has seen them in Studio. The spec is in words, because Claude can't make reference images here. The shapes and the exact glow colors are Claude's choice.

**All twelve:** a cube of 20 studs with the pivot in the middle. Every face has a dock in its middle, 7.1 wide, that ends exactly at the edge of the block. That is where the next part goes. Nothing moves inside the model.

**Shared meshes:** all twelve have the same `Secondary` and the same `Hardware`: the cage, the six docks and the vessel in the middle. So they need 45 different meshes instead of 67, and eight of the 45 are lights. `skeleton()` in `models/kit/block.py` makes the shared part, so don't add anything else to those two channels.

**The CPUs**

| Part | Style | What tells it apart | Glow | Triangles | Without `Detail` |
| --- | --- | --- | --- | --- | --- |
| Secondhand Brain, `SalvageCpu` | Light | An open cage around a brain of old cable, with a car battery and a price tag | None | 34,672 | 26,886 |
| Backseat Driver, `StreetCpu` | Overclocked | A steering wheel on the roof, headlights, cooling fins and two exhaust pipes | None | 31,320 | 17,952 |
| Ringleader, `RiotCpu` | Armored | Two layers of shell with narrow slits, and a ring of studs around every dock | Light behind bars in the slits | 36,666 | 19,788 |
| War Room, `MilitaryCpu` | Core | Barred windows to the core on every side, arrows of a battle plan and a periscope | Four lamps behind bars around the core | 35,788 | 16,104 |
| Mastermind, `SiegeCpu` | Overclocked | A chess rook on every corner, battlements, fins and steam pipes | Four furnace lights behind bars | 34,712 | 25,728 |
| The Unthinkable, `ForbiddenCpu` | Armored | A shell of slate, broken open at one corner, with claws around the docks | A cube inside a cube, purple | 28,432 | 19,800 |

**The frames**

| Part | Style | What tells it apart | Glow | Triangles | Without `Detail` |
| --- | --- | --- | --- | --- | --- |
| Patched Frame, `SalvageFrame` | Crumple | Folded struts and car springs under sheets of scrap | None | 30,230 | 18,782 |
| Roll Cage, `StreetFrame` | Light | Bent race car tubes, foam pads and drilled gussets | None | 27,498 | 21,298 |
| Barricade Frame, `RiotFrame` | Heavy | Closed on every side, behind boards with warning stripes | A small light behind bars on each side | 17,138 | 15,064 |
| Steel Core, `MilitaryFrame` | Frame | Hatches, vents, cable ducts and lifting eyes | Two lamps behind bars | 30,052 | 15,542 |
| Bunker Block, `SiegeFrame` | Crumple | Two halves of a bunker on shock absorbers and folded steel | Two gun slits behind bars | 32,664 | 20,868 |
| Halo Frame, `GodFrame` | Light | Marble columns, golden arches and feathers around a truss | A thin hoop, tilted, white gold | 28,692 | 28,692 |

**Where the personal effects go**, in studs from the pivot (right, front, up):

| Part | Place |
| --- | --- |
| The Unthinkable | The outer cube has its corners at ±6.5. The inner one has the same middle and corners at ±4, turned 20° around (1, 1, 0.4). The hole in the shell faces (1, 1, 1) |
| Halo Frame | The middle of the hoop is the pivot, its radius is 9.7, and its axis is (1, 1, 1). It rests on the struts of the truss |

**Checked by machine:** the build script, for the size, the meshes and loose pieces.

**Not checked:** `lune run models`, how they look in Studio, and what many frames at once cost on a phone.

![The six CPUs from the front right](blocks-cpus-quarter.jpg)

![The six CPUs from the left](blocks-cpus-left.jpg)

![The six CPUs from the front](blocks-cpus-front.jpg)

![The six CPUs from the back](blocks-cpus-back.jpg)

![The six frames from the front right](blocks-frames-quarter.jpg)

![The six frames from the left](blocks-frames-left.jpg)

![The six frames from the front](blocks-frames-front.jpg)

![The six frames from the back](blocks-frames-back.jpg)

**The line-up:** [eight parts in the same gray](blocks-lineup.jpg), in a mixed order. The [key](blocks-lineup-key.md) is in its own file.
