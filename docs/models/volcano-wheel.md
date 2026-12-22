# Slow Burn: the second Forbidden wheel

A tire of volcanic rock that floats on molten lava, around a whirlpool of it (`ForbiddenWheel2`, set World's End). Justin called the design "gold" on 2026-12-22, asked for "minimal movement/animation" and then approved the calm version. It is a showpiece: see [Showpieces](../DESIGN.md#showpieces).

![The approved preview, the game's full model and its light model, from the same camera in a browser scene](volcano-wheel.jpg)

**Size:** 10 wide, 24 deep and 24 high, like the other wheels. The preview had a mounting plate above the tire. In the game the tire fills the height of the block, or it would float over the ground, so the arm on the inside reaches up to the mech on its own. The arm has a window, so the lava shows on that side too.

| Channel | What it is | Color | Full | Light |
| --- | --- | --- | --- | --- |
| `Primary` | The crust: 75 slabs of broken rock | `#645657` | 6,830 | 4,200 |
| `Secondary` | The rim, five spokes and the hub | `#231d27` | 1,552 | 900 |
| `Accent` | The red enamel on them | `#8c1a12` | 730 | 349 |
| `Hardware` | The arm that holds the wheel. Black and red are shades of it | `#8c6464` | 856 | 500 |
| `Detail` | Bolts and the nut in the middle | `#4c4850` | 946 | 119 |
| `Glow` | The lava. Darker lava is a shade of the brightest | `#ffa83c` | 8,756 | 2,999 |

**Two models:** every mech carries the light one, with 9,067 triangles and no bones. The closest few show the full one, with 19,670.

**Bones:** 13 that move: the whirlpool and 12 pieces of crust. `src/shared/VolcanoWheel.luau` has how each one moves and all colors of the effect. `src/client/ShowpiecePlayer.luau` plays it.

**Rolling:** `src/client/Walk.luau` rolls the whole model like any other wheel. The arm is the mesh `Hardware.Fork`, which `src/shared/Fork.luau` hangs on the block instead, so it stays still. The embers and the smoke don't roll along either.

**The effect:** the crust breathes 0.1 studs in and out, one piece after the other. The lava behind the spokes turns once in 8 seconds and glows a little brighter and darker. A few embers and a little smoke rise. Nothing erupts. The preview's faint red trail on the ground is left out (Claude's choice, to keep it calm and light).

**Checked by machine:** `lune run models` (both models have 6 meshes), the build script for the size, `tests/volcanoWheel.luau` (small movement, nothing jumps, the effect doesn't roll) and `tests/showpieces.luau` (the arm stays still).

**Not checked:** Studio, so also not the upload, the colors on Roblox's materials, its real particles, the rolling itself, the speed with 32 mechs, and the wireframe view.
