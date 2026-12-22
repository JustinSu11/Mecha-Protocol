# Dead Stop: the second Forbidden ram plate

A clockwork behind a toothed jaw (`ForbiddenRamPlate2`, set Zero Hour). Justin called the design "gold" on 2026-12-22, asked for "minimal movement/animation" and then approved the calm version. It is a showpiece: see [Showpieces](../DESIGN.md#showpieces).

![The approved preview, the game's full model and its light model, from the same camera in a browser scene](ram-clock.jpg)

**Size:** 24 wide, 8 deep and 16 high, like the other ram plates. The jaw's teeth are shorter than in the preview, because they have to stay inside this block.

| Channel | What it is | Color | Full | Light |
| --- | --- | --- | --- | --- |
| `Primary` | The jaw and the four cylinders | `#5b4d56` | 1,350 | 1,350 |
| `Secondary` | The gears, the teeth, the ring of the dial and the hands. Brass and copper are shades of it | `#f0bd62` | 9,310 | 5,200 |
| `Accent` | The enamel at both ends | `#8c0f2e` | 80 | 80 |
| `Hardware` | The back plate and the axles | `#2e262e` | 1,052 | 900 |
| `Detail` | Bolts and rods | `#8a828c` | 1,982 | 500 |
| `Glow` | The dial, the spring in it and the edges of the windows | `#ff0a5a` | 3,668 | 1,300 |

**Two models:** every mech carries the light one, with 9,330 triangles and no bones. The closest few show the full one, with 17,442.

**Bones:** 13 that move: nine gears, the spring, two hands and the jaw. `src/shared/RamClock.luau` has how each one moves and all colors of the effect. `src/client/ShowpiecePlayer.luau` plays it.

**The effect:** the clock ticks once a second. The big gear moves on by one tooth and drives the six around it, and a few sparks fly where they touch. The spring and the jaw breathe slowly. A little steam comes from the cylinders. Nothing winds up or slams.

**Checked by machine:** `lune run models` (both models have 6 meshes), the build script for the size, and `tests/ramClock.luau`: the teeth of all gears pass at the same speed, the hands keep time, and nothing jumps when the clock starts over.

**Not checked:** Studio, so also not the upload, the colors on Roblox's materials, its real particles, the speed with 32 mechs, and the wireframe view.
