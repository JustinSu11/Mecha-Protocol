# References for auras and effects on high grades

Justin asked on 2026-12-19 for references for "auras and effects for higher rarity parts", and to "look up World of Warcraft mythic sets for the past few expansions". These are from Dragonflight, The War Within and Midnight.

- **Style only.** Take how the effects are built, not their shapes, symbols or armor. Ours have to be our own.
- **The pictures are Blizzard's,** so they are only linked. Never upload them or use them as textures. Each line says what it shows, so you don't have to open it.
- The sets come in four versions, and the mythic one is the rarest. Most pictures show all four next to each other with the **mythic one on the right**, which is what we need: the same design with and without the big effect.

## What the pictures show

| Picture | What the mythic version adds |
| --- | --- |
| Midnight season 3, [Demon Hunter](https://wow.gg/uploads/midnight_season_3_demon_hunter_four_raid_sets_transparent_62deaea540.png) | The others have a small flame on each shoulder. This one has **bright blue bolts that stand out like claws**, and they change its outline. The best example here |
| Midnight season 3, [Shaman](https://wow.gg/uploads/midnight_season_3_shaman_four_raid_sets_transparent_32054598a4.png) | **A second color.** Lava glows in the shoulders, and tall blue flames rise out of it. The others have one color and stay low |
| Midnight season 3, [Warlock](https://wow.gg/uploads/midnight_season_3_warlock_four_raid_sets_transparent_ba320e785c.png) | A lump of burning crystal **held in a metal frame**, with a wisp trailing outward. The glow also lights the metal around it |
| Midnight season 3, [Mage](https://wow.gg/uploads/midnight_season_3_mage_four_raid_sets_transparent_f33cf9f1cd.png) | The shoulder pieces are **made of flame** in the shape of a beast's head, nearly white inside and violet at the edge |
| Midnight season 1, [four sets](https://bnetcmsus-a.akamaihd.net/cms/content_entry_media/DLDUCCLGKEPR1772760251538.png) | Far left: **broken black rock floating over a molten body**, with lava in the gaps. Far right: gold armor with pink fire coming out of vents and tusks that fade into light. The page doesn't say which version these are |
| The War Within season 1, [Priest](https://www.siliconera.com/wp-content/uploads/2024/11/priest-tww-season-one-tier-set-shards-of-living-luster.jpg) | Bright wings turn into **dark ones with a glowing violet edge**, and their tips break into specks |
| The War Within season 1, [Paladin](https://www.siliconera.com/wp-content/uploads/2024/11/entombed-seraphs-radiance-tier-set-tww-season-one.jpg) | Golden light **streams off the tips of the wings**, far past the armor |
| The War Within season 1, [Warrior](https://www.siliconera.com/wp-content/uploads/2024/11/warsculptors-masterwork-warrior-tier-set-tww-season-one.jpg) | Small lightning bolts jump around the horns, with a soft violet glow behind them |
| The War Within season 1, [Death Knight](https://www.siliconera.com/wp-content/uploads/2024/11/exhumed-centurions-relics-death-knight-tier-set-tww-season-one.jpg) | The blades look red-hot and smoke at the tips. Gold metal makes the red stand out |
| The War Within season 1, [Warlock](https://www.siliconera.com/wp-content/uploads/2024/11/warlock-tww-season-one-tier-set-rites-of-the-hexflame-coven.jpg) | A glowing eye floats in an open frame. All four have thin smoke, and the mythic one has thick smoke that spreads |
| Dragonflight season 3, [Warlock, Shaman and Demon Hunter](https://static.icy-veins.com/images/wow/dragonflight/warlock-shaman-dh-small.jpg) | Left: blades that are solid at the base and turn into violet light. Middle: burning logs on the shoulders. Right: violet fire around the horns |

More pictures: [all sets of Midnight season 3](https://wow.gg/guides/midnight-season-3-tier-set-appearances), [The War Within season 1](https://www.siliconera.com/all-wow-the-war-within-tier-sets/), [Dragonflight season 3](https://www.icy-veins.com/wow/how-to-obtain-amirdrassil-tier-sets-in-dragonflight).

## Why they look good

1. **Few places.** The effect sits on the shoulders and the head. The rest of the armor stays calm, so you see where to look.
2. **The energy comes from something.** It burns in a frame, leaks from a crack or runs along an edge. It is never a cloud around the whole body.
3. **The top version changes the outline.** It adds a shape that stands out past the armor, not only more light.
4. **One strong color against the metal,** nearly white in the middle and darker at the edge. Only the very best add a second color.
5. **Two layers.** A solid glowing shape that always shows, and a little movement on top: wisps, sparks or bolts.

## What that means for our grades

These are Claude's choices, to tune once we see them in the game. The table in [DESIGN.md](../../DESIGN.md#part-grades) stays as it is, and this fills it in.

| Grade | The solid glowing shape, part of the model | The movement on top |
| --- | --- | --- |
| 4 to 6, Riot to Siege | Small lights and hot vents | None |
| 7, Warlord | A red-hot edge on a blade, vent or rim | A few embers and a short trail |
| 8, Colossus | One bright core held in a heavy frame | Slow heat haze from the frame |
| 9, Cataclysm | Cracks with light behind them, and a core too big for its frame | Small bolts that jump between two points |
| 10, Extinction | **Dark** plates with only the edge glowing. The tips break into pieces | Specks that drift off the tips |
| 11, God | Pieces that float a little apart, with clean light between them | Light streaming backward off the tips, like feathers |
| 12, Forbidden | Broken armor floating over a burning core, and bolts that stand out like claws | Two colors: the core's, and a second one for the bolts |

Our limits still count:

- **Most of it is the model,** in its one glow mesh, so it costs almost nothing and also shows on a phone. No particles, lights or see-through surfaces inside a part model.
- **The movement goes into `GradeEffects`,** which shows a `Wake` on only one part of each mech, the best one.
- **The part stays readable.** Glowing shapes stand out from one end or edge, stay inside the part's block, and never cover the barrel, the joints or the whole outline.
- **Leave room for the blue and red outlines** that tell friends from enemies. A bolt may cross one, but a glow must not fill it.
- **Movement parts too:** on a leg the glow belongs at the hip or the knee, on a wheel at the hub.
