# Eight ram plates

Claude made these on 2026-12-20 for D70 of the [handoff](../HANDOFF.md), from the shared kit. Nobody has seen them in Studio. The spec is in words, because Claude can't make reference images here. The shapes and the exact glow colors are Claude's choice.

**Size:** 24 x 16 x 8 studs (wide, high, deep). The mount is the pad in the middle of the back.

**Shared meshes:** all eight have the same `Secondary` and the same `Hardware`: the pad, a hub and two tubes with four lugs. So they have 43 meshes, of which 29 are different. Five of those are lights. `carrier()` in `models/kit/ram.py` makes the shared part, so don't add anything else to those two channels.

**How the styles differ:** a Plow is a wedge, a Spiked one has spikes or teeth, a Heavy one is solid, and on a Braced one the shock absorbers show from the back, from above and through its gaps.

| Part | Style | What tells it apart | Glow | Triangles | Without `Detail` |
| --- | --- | --- | --- | --- | --- |
| Snowplow, `JunkRamPlate` | Plow | A bent plow blade out of four sheets that don't match, with a road sign over a hole | None | 8,440 | 4,344 |
| Bull Bar, `SalvageRamPlate` | Braced | Open truck tubes in front of four shock absorbers, with a winch and a hook | None | 16,376 | 15,486 |
| Road Grader, `StreetRamPlate` | Heavy | A solid steel wedge with thick cheeks, warning stripes and two tilt cylinders | None | 5,652 | 2,892 |
| Crowd Breaker, `RiotRamPlate` | Spiked | Thirteen forged spikes on riot armor, over a jaw of nine teeth | Two lights behind bars | 8,756 | 4,886 |
| Mine Plow, `MilitaryRamPlate` | Braced | Two blades with tines that dig, a gap between them, and four shock absorbers | A lamp behind bars | 10,410 | 8,354 |
| Gate Crusher, `SiegeRamPlate` | Heavy | Four courses of solid steel behind the head of a battering ram, with iron straps | Four furnace slits behind bars | 7,270 | 4,482 |
| Judgment, `GodRamPlate` | Plow | A marble prow with an arch, and three leaves on each side whose gold lines fan out from the keyhole | A keyhole, 8.1 studs tall | 3,354 | 3,354 |
| Continent Splitter, `ForbiddenRamPlate` | Braced | Two halves of a map in slate, torn apart by claws of bone, on four shock absorbers | The sea between the land pieces, and the fault in the middle | 11,404 | 11,404 |

**Where the personal effects go**, in studs from the pivot (right, up, front):

| Part | Place |
| --- | --- |
| Judgment | The keyhole lies flat at 3.1 in front. Its round part has its middle at (0, 2.9, 3.1) and a radius of 1.75. Its foot is 3.5 wide and ends at -5.2 |
| Continent Splitter | The sea lies on two planes that slant back: from 1 to 11 studs to each side, and from about 2.7 to 0.8 in front. The fault is at 0.8 in front, from -6.6 to 6.6. The land pieces are one mesh, so they can't drift apart one by one: the effect has to move the light |

**Checked by machine:** the build script, for the size, the meshes and loose pieces.

**Not checked:** `lune run models`, and how they look in Studio.

![The eight ram plates from the front right](rams-quarter.jpg)

![The eight ram plates from the left](rams-left.jpg)

![The eight ram plates from the front](rams-front.jpg)

![The eight ram plates from the back](rams-back.jpg)

**The line-up:** [the eight in the same gray](rams-lineup.jpg), in a mixed order. The [key](rams-lineup-key.md) is in its own file.
