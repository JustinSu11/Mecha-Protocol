# Unwritten: the second Forbidden hover pad

An old spellbook lies open on top of an octagon of runes (`ForbiddenHoverPad2`, set Forbidden Knowledge). One page turns by itself, and a rune circle glows on the ground under the pad. Justin approved this on 2026-12-22 after asking for three changes: the book on top and facing up, no loose pages, and one circle for each pad instead of a big one under the mech. It is a showpiece: see [Showpieces](../DESIGN.md#showpieces).

![Above from close up: the approved preview, the full model, the light model. Below: the preview and the full model from further away, and four pads on a mech. All in a browser scene](spellbook-pad.jpg)

**Size:** 20 wide, 8 high and 20 deep, like the other hover pads. It joins the mech with its left side, and they join with their top.

| Channel | What it is | Color | Full | Light |
| --- | --- | --- | --- | --- |
| `Primary` | The pages and their ink | `#dccb98` | 3,784 | 2,999 |
| `Secondary` | Brass edges, bolts, and the corners of the book | `#e0a045` | 1,532 | 1,300 |
| `Accent` | The leather of the book | `#8a2a9a` | 500 | 500 |
| `Hardware` | The octagon, its clamps, the arms and the mount | `#5a5266` | 1,412 | 1,100 |
| `Detail` | The runes in cyan. They keep this color | `#78ffe6` | 896 | 592 |
| `Glow` | The runes in magenta | `#ff46e6` | 1,020 | 652 |

**The rune circle** is a model of its own, `effects/RuneCircle.glb`: 26 studs across, 1,400 triangles, 2 meshes. `src/client/GroundCircles.luau` lays it on the ground under each pad, along slopes too. It fades above about 22 studs and is gone at 45.

**Two models:** every mech carries the light one, with 7,143 triangles and no bones. The closest few show the full one, with 9,144.

**No textures.** The runes are strokes in the mesh (`models/kit/runes.py`), and the stains on the paper are colors of points.

**Bones:** six that move: the two halves of the book, three strips of the page, and the ring of runes inside the octagon. `src/shared/Spellbook.luau` has how each one moves and all colors of the effect.

**The effect:** a page turns every 7 seconds, the book breathes, the ring and the circle turn slowly, and a few motes sink to the ground.

**Different from the preview:** the faint curtain of falling runes between the pad and the ground is missing, because it needs a texture.

**On top of a mech or underneath** it stands on its edge, like any part that joins with its side.

**Checked by machine:** `lune run models`, the build script for the size, and `tests/spellbook.luau`.

**Not checked:** Studio, so also not the upload, the colors on Roblox's materials, its real particles, circles on real ground, the speed with 32 mechs, and the wireframe view.
