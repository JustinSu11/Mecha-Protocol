# Six CPUs and six frames

Claude made these on 2026-12-20 for D70 of the [handoff](../HANDOFF.md), from the shared kit. Nobody has seen them in Studio. The spec is in words, because Claude can't make reference images here. The shapes and the exact glow colors are Claude's choice.

**All twelve:** a cube of 20 studs with the pivot in the middle. Every face has a dock in its middle, 7.1 wide, that ends exactly at the edge of the block. That is where the next part goes. Nothing moves inside the model.

**Shared meshes:** all twelve have the same `Secondary` and the same `Hardware`: the cage, the six docks and the vessel in the middle. So they need 45 different meshes instead of 67, and eight of the 45 are lights. `skeleton()` in `models/kit/block.py` makes the shared part, so don't add anything else to those two channels.

**How a CPU differs from a frame:** a CPU has a big core, 11 to 13 studs wide, and armor only in its corners, so the core shows on every face. `core()` and `corner()` in the same file make them. A frame has no core, and its armor lies over its faces. This is the second round: the first CPUs had closed shells, and nobody could tell them from the frames of their grade.

**The CPUs**

| Part | Style | What tells it apart | Glow | Triangles | Without `Detail` |
| --- | --- | --- | --- | --- | --- |
| Secondhand Brain, `SalvageCpu` | Light | A brain of old cable, with a car battery and a price tag | None | 29,232 | 21,010 |
| Backseat Driver, `StreetCpu` | Overclocked | An engine that is one ball of cooling fins, a steering wheel on the roof, headlights and exhaust pipes | None | 18,054 | 12,580 |
| Ringleader, `RiotCpu` | Armored | An armored ball, heavy corners and a ring of studs around every dock | A belt around the ball, behind bars | 26,006 | 15,388 |
| War Room, `MilitaryCpu` | Core | A globe with its lines, boards with the arrows of a battle plan and a periscope | Four lamps behind bars around the core | 21,360 | 10,586 |
| Mastermind, `SiegeCpu` | Overclocked | A boiler with riveted belts, a chess rook on every corner and battlements | Four furnace lights behind bars | 21,142 | 15,194 |
| The Unthinkable, `ForbiddenCpu` | Armored | A block of slate that floats in the light, inside corners of slate. One corner is gone | A cube inside a cube, purple | 23,174 | 16,852 |

**The frames**

| Part | Style | What tells it apart | Glow | Triangles | Without `Detail` |
| --- | --- | --- | --- | --- | --- |
| Patched Frame, `SalvageFrame` | Crumple | Folded struts and car springs under sheets of scrap | None | 25,212 | 13,084 |
| Roll Cage, `StreetFrame` | Light | Bent race car tubes, foam pads and drilled gussets | None | 22,550 | 16,202 |
| Barricade Frame, `RiotFrame` | Heavy | Closed on every side, behind boards with warning stripes | A small light behind bars on each side | 12,008 | 9,734 |
| Steel Core, `MilitaryFrame` | Frame | Hatches, vents, cable ducts and lifting eyes | Two lamps behind bars | 25,466 | 10,232 |
| Bunker Block, `SiegeFrame` | Crumple | Two halves of a bunker on shock absorbers and folded steel | Two gun slits behind bars | 28,790 | 16,274 |
| Halo Frame, `GodFrame` | Light | Marble columns, golden arches and feathers around a truss | A thin hoop, tilted, white gold | 23,846 | 23,846 |

**Where the personal effects go**, in studs from the pivot (right, front, up):

| Part | Place |
| --- | --- |
| The Unthinkable | The outer cube has its corners at ±6.5. The inner one has the same middle and corners at ±4, turned 20° around (1, 1, 0.4), with a solid block of 7.6 in it. The missing corner faces (1, 1, 1) |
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
