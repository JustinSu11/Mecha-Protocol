# Dead Stop: the second Forbidden ram plate

A clockwork behind a toothed jaw (`ForbiddenRamPlate2`, set Zero Hour). Justin called the design "gold" on 2026-12-22, asked for "minimal movement/animation" and then approved the calm version. It is a showpiece: see [Showpieces](../design/parts.md#showpieces).

![The approved preview, the game's full model and its light model, from the same camera in a browser scene](ram-clock.jpg)

**Size:** 24 wide, 8 deep and 16 high, like the other ram plates. The jaw's teeth reach as far as this block allows, 3.7 studs. In the preview they reach 4.4.

| Channel | What it is | Color | Full | Light |
| --- | --- | --- | --- | --- |
| `Primary` | The jaw and the four cylinders | `#6b4646` | 1,348 | 1,348 |
| `Secondary` | The gears, the teeth, the ring of the dial and the hands. Brass and copper are shades of it | `#ee8c3c` | 9,182 | 7,000 |
| `Accent` | The enamel at both ends | `#8c0f2e` | 80 | 80 |
| `Hardware` | The back plate and the axles | `#2e262e` | 1,036 | 1,000 |
| `Detail` | Bolts and rods | `#8a828c` | 1,996 | 899 |
| `Glow` | The dial, the spring in it and the edges of the windows | `#ff0a5a` | 3,666 | 2,600 |

**Two models:** every mech carries the light one, with 12,927 triangles and no bones. The closest few show the full one, with 17,308.

**The gears** in the back row stand 0.3 studs further out than at first. Danny's agent measured on 2026-12-22 that their teeth cut into each other. Now the closest two pass with 0.03 studs between them, and `tests/ramClock.luau` turns them by a whole tooth to check it.

**Compared again on 2026-12-22,** after Justin said that parts lost detail on the way into the game: the teeth had become short and blunt, and the spring in the light model had corners. Both are fixed.

**Bones:** 13 that move: nine gears, the spring, two hands and the jaw. `src/shared/RamClock.luau` has how each one moves and all colors of the effect. `src/client/ShowpiecePlayer.luau` plays it.

**The effect:** the clock ticks once a second. The big gear moves on by one tooth and drives the six around it, and a few sparks fly where they touch. The spring and the jaw breathe slowly. A little steam comes from the cylinders. Nothing winds up or slams.

**Checked by machine:** `lune run models` (both models have 6 meshes), the build script for the size, and `tests/ramClock.luau`: the teeth of all gears pass at the same speed, the hands keep time, and nothing jumps when the clock starts over.

**Seen in Studio** on 2026-12-22, in a local copy with 32 mechs at about 60 FPS on a PC: one tick a second, sparks, the red light on the gears and a faint steam. The gold and the iron looked more yellow and more blue than in the preview, so their paints are redder now.

**Not checked:** a phone, and the wireframe view.
