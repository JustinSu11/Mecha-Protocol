# Dragonstorm, the first showpiece

`ForbiddenEmp2`, the second Forbidden EMP. Claude made it on 2026-12-22 after [the film Justin approved](../references/lightning-dragon/README.md). It is in the set Event Horizon, but plays its own effect instead of the set's.

**Size:** 14 wide, 14 high and 14 deep, with the pivot in the middle and the pad on the bottom, like [the other EMPs](emps.md). In the film it was a quarter bigger. Everything above the foot shrank to 80%, so it stays inside its block.

| Channel | What it is | Color | Triangles |
| --- | --- | --- | --- |
| `Primary` | Scales, head, legs, the core, the plate and the three claws of the foot | `#1b2550` | 15,605 |
| `Secondary` | Belly, lips, throat, the ring of the foot | `#444873` | 3,816 |
| `Accent` | Mane, fins, whiskers, tongue, trim | `#b0401a` | 4,568 |
| `Hardware` | 17 boulders, 46 pieces of gravel, antlers, teeth, claws, the pad. In Slate, not in Metal | `#a3968a` | 9,660 |
| `Glow` | The body under the scales, which shows as cracks between them, the eyes, the cracks on the legs, the ring around the core | `#4a7dff` | 5,832 |
| `Detail` | The dark locks under the mane, the inside of the mouth | `#5e1a14` | 1,389 |

**Bones:** 41 that move and one, `Root`, that doesn't: 14 along the spine, the jaw, 8 in the legs, 17 boulders and one for the gravel that circles the core. None is turned and none has a parent. `src/shared/LightningDragon.luau` has how each one moves and all colors of the lightning. `src/client/LightningDragon.luau` plays it.

![From the front, the left and behind](lightning-dragon.jpg)

**The effect,** by the layers of [AGENTS.md](../../AGENTS.md#models):

1. Core: the thin white middle of each spark.
2. Body: the blue light around it, and the glowing cracks.
3. Dark copy: the black core and the dark scales.
4. Motion: a charge runs from the tail to the head twice in 8 seconds. The gravel circles, and dust falls into the core.
5. Contact: static only jumps between boulders that are close, from stone to stone.
6. Debris: the boulders and the gravel.
7. Tail: the burst after each charge dies down over 0.7 seconds.
8. Light: a violet lamp in the core, and a blue one that flashes with the static.

**What it costs:** the 3 closest dragons move at full strength. On a phone and from 400 studs away only the closest one moves, 20 times a second and without lamps or dust. All others rest in the same pose. So do all of them for players who asked for less motion.

![The model with the movement and sparks of the real code, in a browser scene](lightning-dragon-effect.jpg)

**Checked by machine:** `lune run models` (40,870 triangles, 6 meshes), the build script for the size, and `tests/lightningDragon.luau`.

**Not checked:** Studio, so also not the upload of a mesh with bones, the speed with 32 mechs, and the wireframe view, because Claude's computer can't draw it.
