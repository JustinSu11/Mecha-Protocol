# Absolute Zero, the second showpiece

`ForbiddenBlink2`, the second Forbidden blink. Claude made it on 2026-12-22 after [the film Justin approved](../references/ice-wolf/README.md). It is in the set Zero Hour, but plays its own effect instead of the set's.

**Shape:** the ring lies flat on whatever carries the part, and the wolf breaks out of it head first, with its paws on the rim and ice spikes around it. Justin asked for this on 2026-12-22, because the first wolf stood on a foot and only looked right on top of a mech. It comes out along the part's +Y, and the top of its head is toward +Z.

**Size:** 14 wide, 14 high and 14 deep, like [the other blinks](blinks.md).

| Channel | What it is | Color | Triangles |
| --- | --- | --- | --- |
| `Primary` | The wolf | `#95cfff` | 4,692 |
| `Secondary` | The spikes around the ring, the blizzard in it, the ice that floats around | `#95cfff` | 2,230 |
| `Accent` | A strip on each foot of the housing | `#eac49a` | 272 |
| `Hardware` | The ring and its housing | `#353039` | 3,436 |
| `Detail` | The white edges of the ice | `#d9edff` | 6,592 |
| `Glow` | The core that shows through the cracks, and the eyes | `#ff0a5a` | 724 |

**No textures.** The ice has its shades in the colors of its points, as a share of the paint. The frosted edges are thin strips.

**Bones:** six that move and one, `Root`, that doesn't: body, neck, head, jaw, the blizzard and the small ice that floats around. `src/shared/IceWolf.luau` has how each one moves and all colors of the effect. `src/client/ShowpiecePlayer.luau` plays it.

**The effect:** the wolf breathes three times in 8 seconds, and its core glows with it. A cloud of breath leaves its mouth each time. The blizzard turns once in 8 seconds, snow blows out of the ring, and cold air sinks from it. Nothing bursts.

**What it costs:** the 3 closest showpieces of any kind move, wolves and dragons together. On a phone and from 400 studs away only the closest one moves, without lamps, snow or cold air. All others rest.

![The game's model on the front, the side, the top and underneath a mech, in a browser scene](ice-wolf-any-side.jpg)

**Checked by machine:** `lune run models` (17,946 triangles, 6 meshes), the build script for the size, and `tests/iceWolf.luau`.

**Not done:** on the side of a mech, the part has to be turned by hand in the builder until the wolf is upright. The lightning dragon's branch gets code that does it by itself.

**Not checked:** Studio, so also not the upload, the colors on Roblox's materials, its real particles, the speed with 32 mechs, and the wireframe view.
