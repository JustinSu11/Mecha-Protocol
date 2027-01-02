# Unwritten: the second Forbidden hover pad

An old spellbook lies open on top of an octagon of runes (`ForbiddenHoverPad2`, set Forbidden Knowledge). One page turns by itself, and a rune circle glows on the ground under the pad. Justin approved this on 2026-12-22 after asking for three changes: the book on top and facing up, no loose pages, and one circle for each pad instead of a big one under the mech. It is a showpiece: see [Showpieces](../design/parts.md#showpieces).

![The approved preview, the full model and the light model, from close up and from further away, in a browser scene. The blue back light of that scene makes the right page look grey](spellbook-pad.jpg)

**Size:** 20 wide, 8 high and 20 deep, like the other hover pads. It joins the mech with its left side, and they join with their top.

| Channel | What it is | Color | Full | Light |
| --- | --- | --- | --- | --- |
| `Primary` | The pages and their ink | `#d2b27c` | 5,864 | 4,599 |
| `Secondary` | Brass edges, bolts, and the corners and spine of the book | `#e08c3a` | 1,886 | 1,700 |
| `Accent` | The leather of the book | `#8a2a9a` | 564 | 564 |
| `Hardware` | The octagon, its clamps, the arms and the mount | `#5a5266` | 1,412 | 1,100 |
| `Detail` | The runes in cyan, and the torn edges of the pages. They keep this color | `#78ffe6` | 1,280 | 976 |
| `Glow` | The runes in magenta | `#ff46e6` | 928 | 560 |

**The rune circle** is a model of its own, `effects/RuneCircle.glb`: 26 studs across, 1,400 triangles, 2 meshes. `src/client/GroundCircles.luau` lays it on the ground under each pad, along slopes too. It fades above about 22 studs and is gone at 45.

**The falling runes** are another one, `effects/RuneFall.glb`: a ring of faint runes 7 studs high, 704 triangles, 2 meshes. The same script hangs it right under each pad and hides it where it would reach into the ground. It turns slowly with the circle (Claude's choice: in the preview the runes sink).

**Two models:** every mech carries the light one, with 9,499 triangles and no bones. The closest few show the full one, with 11,934.

**No textures.** The runes are strokes in the mesh (`models/kit/runes.py`), and the stains on the paper are colors of points.

**Bones:** six that move: the two halves of the book, three strips of the page, and the ring of runes inside the octagon. `src/shared/Spellbook.luau` has how each one moves and all colors of the effect.

**The effect:** a page turns every 7 seconds, the book breathes, the ring and the circle turn slowly, and a few motes sink to the ground.

**Compared again on 2026-12-22,** after Justin said that parts lost detail on the way into the game: the torn edges of the pages with their thin cyan line, the fine writing, the brass on the spine and the runes under the pad were missing. They are back.

**On top of a mech or underneath** it lies flat like every hover pad, so underneath the mech hides the book.

**Checked by machine:** `lune run models`, the build script for the size, and `tests/spellbook.luau`.

**Seen in Studio** on 2026-12-22, in a local copy with 32 mechs at about 60 FPS on a PC: the circle lies flat on real ground and on slopes, the runes and the circle fade with the pad while aiming, and no hard light spots show on the mech.

**Not checked:** a phone, and the wireframe view.
