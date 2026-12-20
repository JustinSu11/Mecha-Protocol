# The Junk frame, plate and beam

Claude made these on 2026-12-20 for D70 of the [handoff](../HANDOFF.md), from the shared kit, because the first versions looked plain next to the newer parts. Nobody has seen them in Studio. The spec is in words, because Claude can't make reference images here. The shapes are Claude's choice.

**Sizes** in studs (wide, high, deep): the frame is 20 x 20 x 20, the plate 20 x 20 x 4 and the beam 40 x 8 x 12. The mounts, the pads and the shared `Secondary` and `Hardware` are the ones of the [other frames](blocks.md) and the [other plates and beams](panels.md).

| Part | Style | What tells it apart | Glow | Triangles | Without `Detail` |
| --- | --- | --- | --- | --- | --- |
| Scrap Frame, `JunkFrame` | Frame | Cast plates that don't match, with a fuse box, a vent, a pipe and a lifting hook left on | None | 21,884 | 9,468 |
| Road Sign, `JunkPlate` | Plate | One sheet with a riveted arrow, four shot holes, a torn corner and half of a second sign | None | 4,024 | 1,676 |
| Axle Beam, `JunkBeam` | Beam | Two truck rails with a wheel hub at the front, one nut missing, and a leaf spring at the back | None | 14,464 | 7,330 |

**Checked by machine:** the build script, for the size, the meshes and loose pieces.

**Not checked:** `lune run models`, and how they look in Studio.

![From the front right](junk-panels-quarter.jpg)

![From the left](junk-panels-left.jpg)

![From the front](junk-panels-front.jpg)

![From the back](junk-panels-back.jpg)

**The line-up:** [eight parts in the same gray](junk-panels-lineup.jpg), in a mixed order. The [key](junk-panels-lineup-key.md) is in its own file. All eight are Claude's, because `models/parts/` has no scripts from Danny's agent.
