# Dragonstorm, the first showpiece

`ForbiddenEmp2`, the second Forbidden EMP. Claude made it on 2026-12-22 after [the film Justin approved](../references/lightning-dragon/README.md). It is in the set Event Horizon, but plays its own effect instead of the set's.

**Size:** 14 wide, 14 high and 14 deep, with the pivot in the middle and the pad on the bottom, like [the other EMPs](emps.md). In the film it was a quarter bigger. Everything above the foot shrank to 80%, so it stays inside its block.

| Channel | What it is | Color | Triangles |
| --- | --- | --- | --- |
| `Primary` | Skin with its scales, head, legs, mouth, the black ball, the foot and its three claws | `#8fa6f0` | 16,490 |
| `Secondary` | Antlers, teeth, claws and the other pale pieces | `#f4f2f6` | 2,192 |
| `Accent` | Mane, fins and whiskers | `#ff9a4a` | 4,352 |
| `Hardware` | 17 boulders with their cracks and worn edges, and 46 pieces of gravel | `#e6a878` | 11,780 |
| `Glow` | The cracks in the skin and in the boulders, and the eyes | `#589cff` | 6,060 |
| `Detail` | The trim of the claws | `#eac49a` | 358 |

**No textures.** Justin chose that on 2026-12-22, with more detail on the rocks. The version with seven pictures had 26,368 triangles. This one has 41,232, because each scale, crack and chipped edge is a shape of its own. `models/kit/dragon_skin.py` gives each point its color, as a share of the channel's paint: roots darker than tips, corners darker than edges. So each color in the table is the lightest one of its channel, and most of the model is much darker.

**On any side of a mech:** the dragon, the boulders and the black hole always stand upright over their foot. On a wall they look away from the mech, underneath to the front of the part. Justin asked for that on 2026-12-22.

**The light model** has 15,139 triangles in 6 meshes and no bones. Every mech carries it, and the full one only shows on the closest 3. It leaves out the gravel, the worn edges and the cracks of the boulders, and the trim of the claws. Up to 800 studs away, the game adds four still rings of the disk and its soft glows, in the same colors as the moving one, so that nothing changes color when someone walks up to it.

**Bones:** 41 that move and one, `Root`, that doesn't: 14 along the spine, the jaw, 8 in the legs, 17 boulders and one for the gravel that circles the core. None is turned and none has a parent. `src/shared/LightningDragon.luau` has how each one moves and all colors of the lightning. `src/client/LightningDragon.luau` plays it.

![From four sides](lightning-dragon.jpg)

**The effect,** by the layers of [AGENTS.md](../../AGENTS.md#models):

1. Core: the white-hot inner edge of the disk, and the thin white middle of each spark.
2. Body: a disk of gas that winds into the black hole, purple outside, then pink, then white. It is made of seven rings of light with streaks that run around them. The hole bends its light over the top and under the bottom, as in the film Interstellar: a thin bright edge and a soft band around it. All of it is beams and dots that come with Roblox. Around it, the glowing cracks of the dragon.
3. Dark copy: the black ball and the dark scales.
4. Motion: a charge runs from the tail to the head twice in 8 seconds. The gravel circles, and five boulders lose streams of dust to the hole.
5. Contact: static only jumps between boulders that are close, from stone to stone. After each charge a ring races outward, like the pulse of an EMP. It is made of beams: Roblox never showed the first one, which was a particle. When the part fades or cloaks, its effect goes with it.
6. Debris: the boulders and the gravel.
7. Tail: the burst after each charge dies down over 0.7 seconds.
8. Light: a violet lamp in the core, and a blue one that flashes with the static.

**What it costs:** the 3 closest dragons move at full strength. On a phone and from 400 studs away only the closest one moves, 20 times a second and without lamps, dust, streams or every second ring of the disk. All others show the light model in the same pose. So do all of them for players who asked for less motion.

![The model with the movement and sparks of the real code, in a browser scene](lightning-dragon-effect.jpg)

**Checked by machine:** `lune run models`, the build script for the size, `tests/lightningDragon.luau`, and `tests/showpieces.luau` for all 24 ways to turn the part.

**Checked in Studio on 2026-12-22,** with the version before the light model: bones and the colors of points survive the upload. 32 mechs of 10 parts each ran at 51.7 frames per second with the part and at 60 without it.

**Checked in Studio the same day, with the light model:** it stands upright on top, on the side, at the back and underneath, and the black hole stays with it on slopes. Nothing changes color when the full model takes over. 32 mechs of 10 parts each ran at 58.2 frames per second on average over four runs, and at 60.0 without the part.

**Fixed after that check and seen in Studio at 12:30 UTC:** the effect hides when the player's own mech fades out of the way of the aim. The rocks were grey in Roblox, so their paint is warmer. The band around the black hole is one glow instead of 12 rings, which showed as fine lines. 32 mechs ran at 58.7 frames per second over five runs with the part, and at 58.3 and 60.0 in two runs without it.

The ring after a charge is four soft pink arcs instead of a plain line with hard edges. Phones and full-size mechs are not measured yet. Both models are in the shared place since version 227.
