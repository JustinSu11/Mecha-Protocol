# Dead Star: the second Forbidden thruster

A dying star in a cage of plates, like a Dyson sphere. Its fire is drawn off into the nozzle (`ForbiddenThruster2`, set Event Horizon). Justin asked for exactly that on 2026-12-22, called the design "gold", asked for "minimal movement/animation" and then approved the calm version. It is a showpiece: see [Showpieces](../DESIGN.md#showpieces).

![The approved preview, the game's full model and its light model, from the same cameras in a browser scene](star-thruster.jpg)

**Size:** 12 wide, 12 high and 20 deep, like the other thrusters. It bolts on at its front. It is round, so it looks right on every side of a mech. The plates of the preview stuck out of the block. Here they are a little smaller and stay inside.

| Channel | What it is | Color | Full | Light |
| --- | --- | --- | --- | --- |
| `Primary` | The dish behind the star, the collar and ribs of the nozzle, the shells on the spars | `#1b1826` | 2,434 | 1,500 |
| `Secondary` | The plates of the cage and the bands on the nozzle | `#2d2742` | 2,386 | 1,500 |
| `Accent` | Gold rims, clamps, and the middle of each plate | `#e8bd78` | 2,200 | 1,500 |
| `Hardware` | The foot, the bell of the nozzle and the spars | `#3a3542` | 1,602 | 900 |
| `Detail` | Bolts | `#8d86a0` | 1,152 | 200 |
| `Glow` | The star, its arcs, the streams, the lights and the flame in the nozzle. Darker fire is a shade of the brightest | `#ffcf7a` | 12,024 | 4,199 |

**Two models:** every mech carries the light one, with 9,799 triangles and no bones. The closest few show the full one, with 21,798.

**Bones:** 11 that move: the star, the streams, the lights on the spars, and eight groups of plates. `src/shared/DyingStar.luau` has how each one moves and all colors of the effect. `src/client/ShowpiecePlayer.luau` plays it.

**The effect:** the star turns once in 18 seconds and glows a little brighter and darker. The streams wind around the axis like a screw, so turning them makes them run into the nozzle. Lights run along the spars the same way. The plates breathe 0.12 studs. A calm flame always burns in the nozzle, and the flame that every thruster has comes on top while the pilot boosts. The star never collapses.

**Different from the preview (Claude's choices):** the streams are solid ribbons and not see-through, and the red part of the flame in the nozzle is painted onto the bell.

**Checked by machine:** `lune run models` (both models have 6 meshes), the build script for the size, and `tests/dyingStar.luau` (little movement, nothing jumps, everything runs towards the nozzle, the flame leaves at the back).

**Not checked:** Studio, so also not the upload, the colors on Roblox's materials, its real particles, how the calm flame and the boost flame look together, the speed with 32 mechs, and the wireframe view.
