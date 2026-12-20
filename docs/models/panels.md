# Seven plates and seven beams

Claude made these on 2026-12-20 for D70 of the [handoff](../HANDOFF.md), from the shared kit. Nobody has seen them in Studio. The spec is in words, because Claude can't make reference images here. The shapes and the exact glow colors are Claude's choice.

**The plates** fill 20 x 20 x 4 studs. The mount is the pad in the middle of the back. All seven share one `Secondary` and one `Hardware`: the pad, a cross and a frame, with four clamps that hold the armor at its edges.

**The beams** fill 40 x 8 x 12 studs (wide, high, deep). The mount is the pad in the middle of the top. The other pads are on both ends and on the bottom, 14 studs to each side. All seven share one `Secondary` and one `Hardware`: the five pads and a round spine between them.

**Shared meshes:** 76 meshes, of which 52 are different. Ten of those are lights. `bracket()` and `spine()` in `models/kit/panel.py` make the shared parts, so don't add anything else to those two channels.

**The plates**

| Part | Style | What tells it apart | Glow | Triangles | Without `Detail` |
| --- | --- | --- | --- | --- | --- |
| Car Door, `SalvagePlate` | Light | A door from a wreck: pressed ribs, drilled holes, a handle and boards over the window | None | 5,234 | 2,340 |
| Garage Door, `StreetPlate` | Cloaked | Twenty small panels with gaps between them, in two rails | None | 6,318 | 5,458 |
| Crowd Shield, `RiotPlate` | Thick | Three stacked layers, a barred viewport and stripes | Two lights behind bars | 4,740 | 1,882 |
| Field Plate, `MilitaryPlate` | Light | A lattice with holes right through it, a spade, a number plate and a lamp | A lamp behind bars | 4,764 | 2,330 |
| Blast Door, `SiegePlate` | Thick | A vault door in stacked rings, eight locking bolts and a hand wheel | Two lights behind bars | 5,572 | 4,510 |
| Aegis, `GodPlate` | Plate | A round white boss between two folded wings | The boss and twelve short rays | 6,247 | 6,247 |
| Event Horizon, `ForbiddenPlate` | Cloaked | Slate tiles pulled out of line around a black dish | A tilted ring, thicker on one side, and a thin second one | 5,056 | 5,056 |

**The beams**

| Part | Style | What tells it apart | Glow | Triangles | Without `Detail` |
| --- | --- | --- | --- | --- | --- |
| Mended Axle, `SalvageBeam` | Light | An open truss, with chain and two sheets over the break | None | 13,128 | 10,536 |
| Truck Axle, `StreetBeam` | Balanced | A differential in the middle, leaf springs and a finned drum at both ends | None | 11,670 | 8,720 |
| Barrier Beam, `RiotBeam` | Reinforced | Two closed girders with stripes | Four lights behind bars between the plates | 6,830 | 5,942 |
| Gun Carriage, `MilitaryBeam` | Beam | A plain girder with pressed holes, a tool box and a shovel | A lamp behind bars | 10,032 | 6,272 |
| Bridge Girder, `SiegeBeam` | Reinforced | Two girders with crossed straps and gussets | Two lights behind bars | 10,544 | 7,444 |
| Pillar of Heaven, `GodBeam` | Reinforced | Two fluted marble pillars side by side | Light in the grooves | 17,104 | 17,104 |
| Broken Axis, `ForbiddenBeam` | Beam | A slate girder snapped in the middle, with claws at the break | Three compass rings and six needles between the halves | 9,772 | 9,772 |

**Where the personal effects go**, in studs from the pivot (right, up, front):

| Part | Place |
| --- | --- |
| Aegis | The middle of the boss is (0, 0, 1.9), its radius is 2.75. The rays end 5 to 5.9 studs from the middle |
| Event Horizon | The middle of the ring is (0, 0, 1.3), its radius is 5.4, and the plate is 2 deep there. The black dish inside has a radius of 3.9 |
| Pillar of Heaven | The two pillars run along the beam at 3.75 in front of and behind the pivot, from -15 to 15. The light lies 1.8 from their middle |
| Broken Axis | The rings have their middle at the pivot, with radii of 3.3, 3.2 and 2.9. The gap is about 8 wide |

**Checked by machine:** the build script, for the size, the meshes and loose pieces.

**Not checked:** `lune run models`, and how they look in Studio.

![The seven plates from the front right](panels-plates-quarter.jpg)

![The seven plates from the left](panels-plates-left.jpg)

![The seven plates from the front](panels-plates-front.jpg)

![The seven plates from the back](panels-plates-back.jpg)

![The seven beams from the front right](panels-beams-quarter.jpg)

![The seven beams from the left](panels-beams-left.jpg)

![The seven beams from the front](panels-beams-front.jpg)

![The seven beams from the back](panels-beams-back.jpg)

**The line-up:** [eight parts in the same gray](panels-lineup.jpg), in a mixed order. The [key](panels-lineup-key.md) is in its own file.
