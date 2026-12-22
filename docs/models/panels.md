# Seven beams

The seven plates that were on this page are replaced. The new ones are in [plates.md](plates.md).

Claude made these on 2026-12-20 for D70 of the [handoff](../HANDOFF.md), from the shared kit. Nobody has seen them in Studio. The spec is in words, because Claude can't make reference images here. The shapes and the exact glow colors are Claude's choice.

**The beams** fill 40 x 8 x 12 studs (wide, high, deep). The mount is the pad in the middle of the top. The other pads are on both ends and on the bottom, 14 studs to each side. All seven share one `Secondary` and one `Hardware`: the five pads and a round spine between them.

**Shared meshes:** `spine()` in `models/kit/panel.py` makes the shared part, so don't add anything else to those two channels.

**The beams**

| Part | Style | What tells it apart | Glow | Triangles | Without `Detail` |
| --- | --- | --- | --- | --- | --- |
| Mended Axle, `SalvageBeam` | Light | An open truss, with chain and two sheets over the break | None | 13,134 | 10,544 |
| Truck Axle, `StreetBeam` | Balanced | A differential in the middle, leaf springs and a finned drum at both ends | None | 11,672 | 8,720 |
| Barrier Beam, `RiotBeam` | Reinforced | Two closed girders with stripes | Four lights behind bars between the plates | 6,854 | 5,966 |
| Gun Carriage, `MilitaryBeam` | Beam | A plain girder with pressed holes, a tool box and a shovel | A lamp behind bars | 10,026 | 6,266 |
| Bridge Girder, `SiegeBeam` | Reinforced | Two girders with crossed straps and gussets | Two lights behind bars | 10,546 | 7,446 |
| Pillar of Heaven, `GodBeam` | Reinforced | Two fluted marble pillars side by side | Light in the grooves | 17,098 | 17,098 |
| Broken Axis, `ForbiddenBeam` | Beam | A slate girder snapped in the middle, with claws at the break | Three compass rings and six needles between the halves | 9,770 | 9,770 |

**Where the personal effects go**, in studs from the pivot (right, up, front):

| Part | Place |
| --- | --- |
| Pillar of Heaven | The two pillars run along the beam at 3.75 in front of and behind the pivot, from -15 to 15. The light lies 1.8 from their middle |
| Broken Axis | The rings have their middle at the pivot, with radii of 3.3, 3.2 and 2.9. The gap is about 8 wide |

**Checked by machine:** the build script, for the size, the meshes and loose pieces.

**Not checked:** `lune run models`, and how they look in Studio.

![The seven beams from the front right](panels-beams-quarter.jpg)

![The seven beams from the left](panels-beams-left.jpg)

![The seven beams from the front](panels-beams-front.jpg)

![The seven beams from the back](panels-beams-back.jpg)

**The line-up:** [eight parts in the same gray](panels-lineup.jpg), in a mixed order. The [key](panels-lineup-key.md) is in its own file.
