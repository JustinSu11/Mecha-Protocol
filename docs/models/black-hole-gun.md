# The black hole railgun: the Forbidden railgun

A black hole hangs in the middle of a railgun, and a broken ring of armor turns around it (`ForbiddenRailgun`, set Event Horizon). It takes the place of the older model of this part. Justin saw the first version on 2026-12-22 and wanted it "even grander". Justin called the second one "perfect", and that is this one. It is a showpiece: see [Showpieces](../design/parts.md#showpieces).

![From left to right: the approved preview, the game's full model and its light model, from the same cameras in a browser scene](black-hole-gun.jpg)

**Size:** 10 wide, 10 high and 48 deep, like every railgun. It mounts on its left side. Its ring stands 6 studs above and below that block, as in the approved preview, and what gets hit is still the block. So a part right above or below it can cut into the ring.

| Channel | What it is | Color | Full | Light |
| --- | --- | --- | --- | --- |
| `Primary` | The plates and the ring | `#34324a` | 5,706 | 2,600 |
| `Secondary` | The black hole | `#07060c` | 1,520 | 700 |
| `Accent` | Gold edges, spines, hoops, spikes, prongs and the thin hoop around the hole | `#c9a76a` | 16,428 | 3,586 |
| `Hardware` | The mount, the rails and the spear at the back | `#0f1015` | 3,200 | 1,200 |
| `Detail` | Loose rocks | `#8c7448` | 504 | 200 |
| `Glow` | The windows with their stars, the light around the hole and in the barrel. Darker light is a shade of the brightest | `#cdb6ff` | 11,376 | 5,199 |

**Two models:** every mech carries the light one, with 13,485 triangles and no bones. The closest few show the full one, with 38,734.

**Bones:** 36 that move: the disc of light, the light in the barrel, the thin hoop, the ring with its 14 pieces, 14 plates on the barrel and 4 on the tail. `src/shared/BlackHoleGun.luau` has how each one moves and all colors of the effect. `src/client/ShowpiecePlayer.luau` plays it.

**The effect:** the light turns around the hole and runs into it from the barrel. The ring turns once in two minutes, and its pieces float 0.16 studs. The plates float 0.1 studs. Two soft rings that face the camera, six flat bands that lie in the disc, two thin lines of light and a glow lie over the model. Dust falls into the hole, and a few rocks (`effects/HoleRubble.glb`) drift around it. Rings and lines are new in `ShowpieceKit`, so other showpieces can use them too.

**A bright line around the hole from every side:** two balls around it are turned inside out, so the game only draws their far side.

**Different from the preview (Claude's choices):** the thin gold hoop stands at another angle and the rocks turn with the ring, so that nothing reaches into the mech.

**Checked by machine:** `lune run models` (both models have 6 meshes), the build script for the size, and `tests/blackHoleGun.luau` (little movement, nothing jumps, all light runs into the hole, it fades with the part).

**Not checked:** Studio, so also not the upload, the colors on Roblox's materials, its real beams, the speed with 32 mechs, and the wireframe view.
