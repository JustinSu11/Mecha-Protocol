# Dead Star: the second Forbidden thruster

A dying star in a cage of plates, like a Dyson sphere. Its fire is drawn off into the nozzle (`ForbiddenThruster2`, set Event Horizon). Justin asked for exactly that on 2026-12-22, called the design "gold", asked for "minimal movement/animation" and then approved the calm version. It is a showpiece: see [Showpieces](../design/parts.md#showpieces).

![The approved preview, the game's full model and its light model, from the same cameras in a browser scene](star-thruster.jpg)

**Size:** 12 wide, 12 high and 20 deep, like the other thrusters. It bolts on at its front. It is round, so it looks right on every side of a mech. The plates of the preview stuck out of the block. Here they are a little smaller and stay inside.

| Channel | What it is | Color | Full | Light |
| --- | --- | --- | --- | --- |
| `Primary` | The dish behind the star, the collar and ribs of the nozzle, the shells on the spars | `#38200f` | 2,434 | 1,500 |
| `Secondary` | The plates of the cage and the bands on the nozzle | `#44281a` | 2,386 | 1,500 |
| `Accent` | Gold rims, clamps, and the middle of each plate | `#eaa860` | 2,200 | 1,500 |
| `Hardware` | The foot, the bell of the nozzle and the spars | `#462814` | 1,602 | 900 |
| `Detail` | Bolts | `#8d86a0` | 1,152 | 200 |
| `Glow` | The star, its arcs, the streams, the lights and the flame in the nozzle. Darker fire is a shade of the brightest | `#ffb056` | 19,240 | 4,199 |

**Two models:** every mech carries the light one, with 9,799 triangles and no bones. The closest few show the full one, with 29,014.

**Bones:** 11 that move: the star, the streams, the lights on the spars, and eight groups of plates. `src/shared/DyingStar.luau` has how each one moves and all colors of the effect. `src/client/ShowpiecePlayer.luau` plays it.

**The effect:** the star turns once in 18 seconds and glows a little brighter and darker. The streams wind around the axis like a screw, so turning them makes them run into the nozzle. In the model they are flat bands and threads of different widths. The glow is moving Roblox beams with Roblox's own soft dot on them, like the disk of the lightning dragon, so light runs from the star to the nozzle and no picture is needed. Lights run along the spars the same way. The plates breathe 0.12 studs. A calm flame always burns in the nozzle and reaches about 7 studs out of it: a red skirt that draws together, streaks that run down it, and a pale core. It is made of beams too. The big flame of every thruster comes on top while the pilot boosts. The star never collapses.

**Different from the preview (Claude's choices):** the flame has soft edges instead of a clear outline, and the red heat inside of the bell is part of the model. The first game version had solid streams, a thin puff of a flame and a coarser star. That was too far from the preview, so it was redone.

**Compared again on 2026-12-22,** after Justin said that parts lost detail on the way into the game: the plates were too small and the streams looked like a net of even wires. The plates are a fifth bigger, and the streams are uneven bands.

**Checked by machine:** `lune run models` (both models have 6 meshes), the build script for the size, and `tests/dyingStar.luau` (little movement, nothing jumps, everything runs towards the nozzle, the light has no gap between the star and the nozzle, the flame leaves at the back and reaches out of the bell).

**Seen in Studio** on 2026-12-22, in a local copy with 32 mechs at about 60 FPS on a PC: the light runs from the star into the nozzle, the calm flame points out on every side, and the boost flame covers it. The hull looked blue under the sky, so it is plain plastic in a warmer brown now, and measures more red than blue in the sun and in the shade, except for one narrow strip under the nozzle. The light model's star had less dark red than the full one, so it gets the full one's shades and more of the dark ones (Claude's choice). On a mech the two look about equally dark. Both are in the shared place since version 264 (backup 263).

**Not checked:** a phone, and the wireframe view.
