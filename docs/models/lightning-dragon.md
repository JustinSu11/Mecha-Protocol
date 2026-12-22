# Dragonstorm, the first showpiece

`ForbiddenEmp2`, the second Forbidden EMP. Claude made it on 2026-12-22 after [the film Justin approved](../references/lightning-dragon/README.md). It is in the set Event Horizon, but plays its own effect instead of the set's.

**Size:** 14 wide, 14 high and 14 deep, with the pivot in the middle and the pad on the bottom, like [the other EMPs](emps.md). In the film it was a quarter bigger. Everything above the foot shrank to 80%, so it stays inside its block.

| Channel | What it is | Color | Triangles |
| --- | --- | --- | --- |
| `Primary` | Skin with its scales, head, legs, mouth, the black ball, the foot and its three claws | `#8fa6f0` | 16,490 |
| `Secondary` | Antlers, teeth, claws and the other pale pieces | `#f4f2f6` | 2,192 |
| `Accent` | Mane, fins and whiskers | `#ff9a4a` | 4,352 |
| `Hardware` | 17 boulders with their cracks and worn edges, and 46 pieces of gravel | `#f0e6e0` | 11,780 |
| `Glow` | The cracks in the skin and in the boulders, and the eyes | `#589cff` | 6,060 |
| `Detail` | The trim of the claws | `#eac49a` | 358 |

**No textures.** Justin chose that on 2026-12-22, with more detail on the rocks. The version with seven pictures had 26,368 triangles. This one has 41,232, because each scale, crack and chipped edge is a shape of its own. `models/kit/dragon_skin.py` gives each point its color, as a share of the channel's paint: roots darker than tips, corners darker than edges. So each color in the table is the lightest one of its channel, and most of the model is much darker.

**Bones:** 41 that move and one, `Root`, that doesn't: 14 along the spine, the jaw, 8 in the legs, 17 boulders and one for the gravel that circles the core. None is turned and none has a parent. `src/shared/LightningDragon.luau` has how each one moves and all colors of the lightning. `src/client/LightningDragon.luau` plays it.

![From four sides](lightning-dragon.jpg)

**The effect,** by the layers of [AGENTS.md](../../AGENTS.md#models):

1. Core: the white-hot inner edge of the disk, and the thin white middle of each spark.
2. Body: a disk of gas that winds into the black hole, purple outside, then pink, then white. It is made of seven rings of light with streaks that run around them. The hole bends its light over the top and under the bottom, as in the film Interstellar: a thin bright edge, a gap, and one band that fades outward. All of it is beams and dots that come with Roblox. Around it, the glowing cracks of the dragon.
3. Dark copy: the black ball and the dark scales.
4. Motion: a charge runs from the tail to the head twice in 8 seconds. The gravel circles, and five boulders lose streams of dust to the hole.
5. Contact: static only jumps between boulders that are close, from stone to stone. After each charge a ring races outward, like the pulse of an EMP. It is made of beams: Roblox never showed the first one, which was a particle.
6. Debris: the boulders and the gravel.
7. Tail: the burst after each charge dies down over 0.7 seconds.
8. Light: a violet lamp in the core, and a blue one that flashes with the static.

**What it costs:** the 3 closest dragons move at full strength. On a phone and from 400 studs away only the closest one moves, 20 times a second and without lamps, dust, streams or every second ring of the disk. All others rest in the same pose. So do all of them for players who asked for less motion.

![The model with the movement and sparks of the real code, in a browser scene](lightning-dragon-effect.jpg)

**Checked by machine:** `lune run models` (41,232 triangles, 6 meshes), the build script for the size, and `tests/lightningDragon.luau`.

**Not checked:** Studio, so also not the upload of a mesh with bones and colors, how the colors look on Roblox's materials, whether the disk and the dust turn the same way, the speed with 32 mechs, and the wireframe view, because Claude's computer can't draw it.
