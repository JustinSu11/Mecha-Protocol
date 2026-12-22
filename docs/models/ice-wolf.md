# Absolute Zero, the second showpiece

`ForbiddenBlink2`, the second Forbidden blink. Claude made it on 2026-12-22 after [the film Justin approved](../references/ice-wolf/README.md). It is in the set Zero Hour, but plays its own effect instead of the set's.

**Size:** 14 wide, 14 high and 14 deep, like [the other blinks](blinks.md). In the film everything above the foot was a quarter bigger, and the crown of spikes reached past the block. The spikes are shorter and stand more upright here, so they stay inside.

| Channel | What it is | Color | Triangles |
| --- | --- | --- | --- |
| `Primary` | The wolf's body and head | `#95cfff` | 5,505 |
| `Secondary` | Ice on the foot, the crown, the blizzard in the ring | `#95cfff` | 3,491 |
| `Accent` | Trim of the cradle | `#eac49a` | 52 |
| `Hardware` | The ring, its cradle and the cooling fins | `#353039` | 4,272 |
| `Detail` | The white edges of the ice | `#d9edff` | 8,052 |
| `Glow` | The core that shows through the cracks, and the eyes | `#ff0a5a` | 724 |

**No textures.** The ice has its shades in the colors of its points, as a share of the paint. The frosted edges are thin strips.

**Bones:** seven that move and one, `Root`, that doesn't: body, tail, neck, head, jaw, the blizzard and the small ice that floats around. `src/shared/IceWolf.luau` has how each one moves and all colors of the effect. `src/client/IceWolf.luau` plays it.

**The effect:** the wolf breathes three times in 8 seconds, and its core glows with it. A cloud of breath leaves its mouth each time. The blizzard turns once in 8 seconds, snow blows out of the ring, and cold air sinks over the foot. Nothing bursts.

**What it costs:** the 3 closest showpieces of any kind move, wolves and dragons together. On a phone and from 400 studs away only the closest one moves, without lamps, snow or cold air. All others rest.

![The film on the left, the game's model with the movement of the real code on the right, in a browser scene](ice-wolf-film-vs-game.jpg)

**Checked by machine:** `lune run models` (22,096 triangles, 6 meshes), the build script for the size, and `tests/iceWolf.luau`.

**Not checked:** Studio, so also not the upload, the colors on Roblox's materials, its real particles, the speed with 32 mechs, and the wireframe view.
