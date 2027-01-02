# Legs, cannon and launcher made from scratch

The game models of seven parts that Justin approved as previews on 2026-12-22: "The 5 legs are good", "Yeah works for me" about the cannon, and "Yes on the launcher as well". The rules for these parts are in [New parts from scratch](../design/parts.md#new-parts-from-scratch).

![War elephant, mountain, fault, rose window, last world, cannon and launcher](from-scratch.jpg)

| Part | Set | Design | Its one movement | Triangles, on every mech / up close | Meshes |
| --- | --- | --- | --- | --- | --- |
| Royal Elephant, `WarlordReverseLeg2` | Elephant Guard | Rows of steel tiles, tusks and red cloth over a shin that is a trunk | The oil lamps swing a little | 9,732 / 73,299 | 15 |
| Hanging Mountain, `ColossusQuadLeg` | Living Mountain | A mountain with snow, moss and tiny pines | Water falls from ledge to ledge | 9,702 / 50,923 | 13 |
| Fault Skater, `CataclysmSkateLeg` | Faultline | Layers of rock, split down the middle, on two pairs of millstones | The halves slide against each other, slowly | 9,297 / 70,879 | 15 |
| First Ray, `GodArchSpiderLeg` | Sunrise | A pointed arch of white stone with a rose window and stained glass | The light behind the glass breathes | 9,339 / 76,851 | 14 |
| Doomjaw, `ForbiddenSpiderLeg2` | World's End | A black claw that crushes a small world, with the core burning in the gaps | A ring of rubble and a small moon turn around it | 9,386 / 58,937 | 14 |
| Wrath, `GodCannon` | Final Judgment | A heavy steel barrel with a loaded shell in an open chamber | Two bands of law turn around the chamber, in opposite directions | 7,496 / 48,479 | 6 |
| Warlord's Welcome, `WarlordLauncher` | Red Banner | A short, wide barrel in red armor with a brass muzzle | Four banners wave behind it | 7,580 / 23,492 | 5 |

Six of them take the place of an older model with the same ID, so names, saves and sets stay as they are. The war elephant is a second design for its type, and its name is Claude's choice.

**Checked:** `lune run models` passes all seven, no mesh has more than 20,000 triangles, and every one stays inside its block. Each was compared with the approved preview from the same cameras.

## Their effects in the game

`src/shared/CalmScenes.luau` has one scene for each of them, and for [Heaven's Gate and Thunderhead](../references/new-parts/README.md). `src/client/ShowpiecePlayer.luau` plays them. All of this is Claude's choice, except the looks:

- **No bones.** A scene turns or slides whole meshes, or hangs a small extra model on the part. The banners, the rubble around the world and the trail over its blade are such models. They come from the same build scripts, as `effects/WarBanner.glb`, `effects/WorldRing.glb` and `effects/WorldTrail.glb`, and have to be uploaded with the parts.
- **A second, finer model for up close.** Justin said on 2026-12-22 that "we lost some detail in the parts when moving over". The previews drew stains, grain, layers of rock, coasts and lava with shaders, which Roblox doesn't have, and painted parts can't have textures. So the five legs and the cannon also export `<ID>Full`: the same meshes, cut finer where the color changes, with those patterns saved as point colors (`models/kit/fine.py`). Chipped paint is made of small flat pieces. `FullSkin.lay` puts them over the plain meshes of the closest 8 parts on a computer. The builder and the shop always show them. Phones and mechs further away keep the plain model, so there the detail stays coarser. The table above counts the plain model, and the finer ones have 34,000 to 77,000 triangles.
- **A light model for crowds.** The first test in Studio on 2026-12-22 ran at 52 frames per second with 32 mechs, and most of the loss came from the models. So the model that every mech carries (`PLAIN` in each script) has an eighth to a third of the triangles with the same outline and without bits under 0.6 studs, and only the few meshes that make up 90% of its outline throw a shadow, and the whole one shows up close. Heaven's Gate (7,496 / 34,941) and Thunderhead (7,642 / 35,302) have both too.
- **Made for daylight.** The previews were dark, and light that only adds up is gone in front of the bright sky of the arena. So soft light covers what is behind it a little (`covers`), glows start more orange and rock browner than they should look, and lamps end before the body of the mech. Roblox also draws Neon with much more contrast by day: a color of 143 out of 255 shows as about 215, and one under about 55 as 0. So the gold glows start out pink, and the water of the mountain gets streaks that are close together.
- **The patterns don't move.** In the previews, the lava and the water also changed their pattern slowly. Point colors can't.
- **The world is a little smaller than in the preview,** because the block of the leg is only 12 studs deep.
- **The closest 8 parts play, and 3 on a phone.** All others rest. The showpieces with bones have their own limit.
- **They play instead of the effect of their set,** and one color changes all of it.
- **The builder shows them at rest,** with their light.
- **The flames of the elephant's lamps don't swing,** because a leg can't have more than 15 meshes. So the lamps swing less than in the preview.

**Checked:** `lune run tests/calmScenes` plays them with the real client code. The positions, turns and colors from that code were rendered on the game models in a browser, next to the approved previews.

**Tested in Studio on 2026-12-22,** in a local copy on one PC: the shapes, the light and the shots look right by day. In a playtest with 32 walking mechs in view, the parts ran at 44 frames per second, and the older parts in the same spots at 47. With 10 mechs both ran at 60, but the slowest 1% of the frames is slower with the new ones (about 42 against 50).

**Not done:** nobody has tried them on a phone.

**References:** [elephant armor in Leeds](https://smartify.org/artworks/elephant-armour-bargustavan-i-pil), [Gothic windows](https://smarthistory.org/gothic), [Mons Meg, an iron bombard](https://en.wikipedia.org/wiki/Mons_Meg), and the ones in [New parts](../references/new-parts/README.md#real-references).
