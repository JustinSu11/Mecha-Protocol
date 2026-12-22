# Absolute Zero, the second showpiece

`ForbiddenBlink2`, the second Forbidden blink. Claude made it on 2026-12-22 after [the film Justin approved](../references/ice-wolf/README.md). It is in the set Zero Hour, but plays its own effect instead of the set's.

**Shape:** the ring lies flat on whatever carries the part, and the wolf breaks out of it head first, with its paws on the rim and ice spikes around it. Justin asked for this on 2026-12-22, because the first wolf stood on a foot and only looked right on top of a mech. It comes out along the part's +Y, and the top of its head is toward +Z.

**Size:** 14 wide, 14 high and 14 deep, like [the other blinks](blinks.md).

| Channel | What it is | Color | Full | Light |
| --- | --- | --- | --- | --- |
| `Primary` | The wolf | `#95cfff` | 4,692 | 2,599 |
| `Secondary` | The spikes around the ring, the blizzard in it, the ice that floats next to the wolf | `#95cfff` | 2,230 | 1,296 |
| `Accent` | A strip on each foot of the housing | `#eac49a` | 272 | 272 |
| `Hardware` | The ring and its housing | `#353039` | 3,436 | 3,436 |
| `Detail` | The white edges of the ice | `#d9edff` | 6,592 | 2,200 |
| `Glow` | The core that shows through the cracks, and the eyes | `#ff0a5a` | 724 | 499 |

**Two models:** every mech carries the light one, with 10,302 triangles and no bones. `src/client/FullSkin.luau` puts the full one, with 17,946, over it on the closest few.

**No textures.** The ice has its shades in the colors of its points, as a share of the paint. The frosted edges are thin strips.

**Bones:** seven that move: body, neck, head, jaw, the blizzard, and two for the small ice that floats next to the wolf. `Still` holds the ice that doesn't move, and `Root` the steel. `src/shared/IceWolf.luau` has how each one moves and all colors of the effect. `src/client/ShowpiecePlayer.luau` plays it.

**The effect:** the wolf breathes three times in 8 seconds, and its core glows with it. A cloud of breath leaves its mouth each time. The blizzard turns once in 8 seconds, snow blows past the wolf, and cold air sinks from the edge of the ring. The small shards stay in place and only float, because Justin asked for no swirling. Nothing bursts.

**What it costs:** the 3 closest showpieces of any kind move, wolves and dragons together. On a phone and from 400 studs away only the closest one moves, without lamps, snow or cold air. All others show the light model.

![The game's model on the front, the side, the top and underneath a mech, in a browser scene](ice-wolf-any-side.jpg)

![The full model above, the light one below, from the same cameras](ice-wolf-light.jpg)

**Checked by machine:** `lune run models` (both models have 6 meshes), the build script for the size, and `tests/iceWolf.luau`.

**On a wall** `src/shared/Upright.luau` turns the ice around the way it sticks out, so the wolf is upright. The steel stays. On top and underneath, the wolf faces the way the player turned the part.

**Seen in Studio on 2026-12-22,** in a local copy: the colors, bones, breath and all four sides look like the approved preview, it fades with the part in front of the aim, and 32 small mechs with one wolf each hold 60 FPS, the same as without. All 12 meshes are uploaded (`models/assets.json`).

**Fixed after that:** cold air and snow stayed hidden behind the ice, so they now start around it. The light of the ring burned a white spot into the mech, so it only shines away from the mech now. The effect colors are a little stronger, so that paint shows on them. A second look in Studio showed the cold air, the snow and the paint working. The light still burned its spot under a mech then, and the change that points it away from the mech has not been seen in Studio.

**In the shared place** since version 232 on 2026-12-22. Version 231 is the backup.

**Not checked:** painting by hand in the builder, the right side and the back of a mech, cloaking, big mechs, phones, and the wireframe view.
