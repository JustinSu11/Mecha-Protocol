# Slow Burn: the second Forbidden wheel

A tire of volcanic rock that floats on molten lava, around a whirlpool of it (`ForbiddenWheel2`, set World's End). Justin called the design "gold" on 2026-12-22, asked for "minimal movement/animation" and then approved the calm version. It is a showpiece: see [Showpieces](../design/parts.md#showpieces).

![The approved preview, the game's full model and its light model, from the same camera in a browser scene](volcano-wheel.jpg)

**Size:** 10 wide, 24 deep and 24 high, like the other wheels. The preview had a mounting plate above the tire. In the game the tire fills the height of the block, or it would float over the ground, so the arm on the inside reaches up to the mech on its own. The arm has a window, so the lava shows on that side too.

| Channel | What it is | Color | Full | Light |
| --- | --- | --- | --- | --- |
| `Primary` | The crust: 75 slabs of broken rock | `#75563f` | 5,568 | 5,568 |
| `Secondary` | The rim, five spokes and the hub | `#231d27` | 1,994 | 1,400 |
| `Accent` | The red enamel on them | `#8c1a12` | 870 | 600 |
| `Hardware` | The arm that holds the wheel. Black and red are shades of it | `#8c6464` | 900 | 600 |
| `Detail` | Bolts and the axle in the middle | `#4c4850` | 734 | 260 |
| `Glow` | The lava. Darker lava is a shade of the brightest | `#ff8e2c` | 10,504 | 8,999 |

**Two models:** every mech carries the light one, with 17,427 triangles and no bones. The closest few show the full one, with 20,570.

**Compared again on 2026-12-22,** after Justin said that parts lost detail on the way into the game: the rock had become smooth and even, the cracks wide and flat orange, and the ring stood out in front of the rock. The slabs are broken faces of different shades again, with thin dark-red veins, the cracks are thin, the ring sits deep in the rock, and the hub is open.

**Bones:** 13 that move: the whirlpool and 12 pieces of crust. `src/shared/VolcanoWheel.luau` has how each one moves and all colors of the effect. `src/client/ShowpiecePlayer.luau` plays it.

**Rolling:** `src/client/Walk.luau` rolls the whole model like any other wheel. The arm is the mesh `Hardware.Fork`, which `src/shared/Fork.luau` hangs on the block instead, so it stays still. The embers and the smoke don't roll along either.

**The effect:** the crust breathes 0.1 studs in and out, one piece after the other. The lava behind the spokes turns once in 8 seconds and glows a little brighter and darker. A few embers and a little smoke rise. Nothing erupts. The preview's faint red trail on the ground is left out (Claude's choice, to keep it calm and light).

**Checked by machine:** `lune run models` (both models have 6 meshes), the build script for the size, `tests/volcanoWheel.luau` (small movement, nothing jumps, the effect doesn't roll) and `tests/showpieces.luau` (the arm stays still).

**Seen in Studio** on 2026-12-22, in a local copy with 32 mechs at about 60 FPS on a PC: it rolls as far as the mech drives, and the arm stays upright between the wheel and the mech on both sides. The smoke was too dark and thin to notice in daylight, so it is now pale and thicker, like in the approved preview. It shows up close and from the player's camera, standing and driving, and 32 mechs with four of these wheels stay at about 60 FPS.

**Not checked:** a phone, and the wireframe view.
