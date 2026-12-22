# Dragonstorm, the first showpiece

`ForbiddenEmp2`, the second Forbidden EMP. Claude made it on 2026-12-22 after [the film Justin approved](../references/lightning-dragon/README.md). It is in the set Event Horizon, but plays its own effect instead of the set's.

**Size:** 14 wide, 14 high and 14 deep, with the pivot in the middle and the pad on the bottom, like [the other EMPs](emps.md). In the film it was a quarter bigger. Everything above the foot shrank to 80%, so it stays inside its block.

| Channel | What it is | Color | Triangles |
| --- | --- | --- | --- |
| `Primary` | Skin, head, legs, eyes, the black ball, the foot and its three claws | `#2b3a72` | 9,747 |
| `Secondary` | Antlers, teeth, claws and the other pale pieces | `#b4bcda` | 2,192 |
| `Accent` | Mane, fins, whiskers, mouth | `#c4552c` | 4,477 |
| `Hardware` | 17 boulders and 46 pieces of gravel | `#a39c98` | 8,626 |
| `Glow` | The light in the foot, and cracks in the boulders on the side that the core pulls at | `#8a5cff` | 964 |
| `Detail` | The trim of the claws | `#eac49a` | 362 |

**Pictures:** Justin allowed them on 2026-12-22 if they are light. `models/kit/dragon_skin.py` draws five for the model, and `models/kit/dragon_core.py` two for the black hole. Together they have 0.8 million pixels. The first version had 3.7 million without the black hole, and looked the same.

| Picture | Pixels | What it is |
| --- | --- | --- |
| `DragonSkin_color`, `DragonSkin_glow` | 512 | Scales, head and eyes, and the electric cracks between them |
| `DragonShades_color` | 128 | Shades from root to tip for the mane, fins, antlers and teeth |
| `Boulder_color`, `Boulder_normal` | 256 | Broken stone |
| `CoreDisk`, `CoreLens` | 256 | The disk of gas, and its light bent around the hole. White, so the game colors them |

**Bones:** 41 that move and one, `Root`, that doesn't: 14 along the spine, the jaw, 8 in the legs, 17 boulders and one for the gravel that circles the core. None is turned and none has a parent. `src/shared/LightningDragon.luau` has how each one moves and all colors of the lightning. `src/client/LightningDragon.luau` plays it.

![From four sides](lightning-dragon.jpg)

**The effect,** by the layers of [AGENTS.md](../../AGENTS.md#models):

1. Core: the white-hot inner edge of the disk, and the thin white middle of each spark.
2. Body: a disk of gas that winds into the black hole, purple outside, then pink, then white. The hole bends its light over the top and under the bottom, as in the film Interstellar. Around it, the glowing cracks of the dragon.
3. Dark copy: the black ball and the dark scales.
4. Motion: a charge runs from the tail to the head twice in 8 seconds. The gravel circles, and five boulders lose streams of dust to the hole.
5. Contact: static only jumps between boulders that are close, from stone to stone. After each charge a ring races outward, like the pulse of an EMP.
6. Debris: the boulders and the gravel.
7. Tail: the burst after each charge dies down over 0.7 seconds.
8. Light: a violet lamp in the core, and a blue one that flashes with the static.

**What it costs:** the 3 closest dragons move at full strength. On a phone and from 400 studs away only the closest one moves, 20 times a second and without lamps, dust, streams or the pink part of the disk. All others rest in the same pose. So do all of them for players who asked for less motion.

![The model with the movement and sparks of the real code, in a browser scene](lightning-dragon-effect.jpg)

**Checked by machine:** `lune run models` (26,368 triangles, 6 meshes), the build script for the size, and `tests/lightningDragon.luau`.

**Not checked:** Studio, so also not the upload of a mesh with bones and pictures, whether the disk and the dust turn the same way, the speed and memory with 32 mechs with and without the pictures, and the wireframe view, because Claude's computer can't draw it.
