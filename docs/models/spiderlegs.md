# The 24 spider legs, each with its own design

**Rebuilt since 2026-12-24.** [The rebuilt guns and legs](rebuilt.md) shows which ones look different now.

Claude built these on 2026-12-22. Justin saw one hooked and one arched spider leg, wants both in every grade, and wants every part of a type to have its own design. Hooked and arched legs of one grade have the same stats and styles. Only the looks differ.

What each shape shares: the joints in `LegSkin.SHAPES`, one black knee, a black ankle and one sharp tip. What differs: the thigh, the blade and the point. `HOOKED` and `HIGH` in `models/kit/spiderleg.py` say which leg has what. The base is [Mech Revolution's spider leg](../references/mech-look/README.md#spider-legs).

[All 24 in plain grey](spiderlegs-grey.jpg) show that the shape alone tells them apart. These are test renders in Blender. The flames, sparks, shards and rings aren't in the models. The game draws them in code from the part's [set](../references/effects/sets.md), so they will look somewhat different there.

## Hooked

![The twelve hooked legs, Junk at the top left to Forbidden at the bottom right](spiderlegs-hooked.jpg)

| Part | Design | Colors | Set | Triangles |
| --- | --- | --- | --- | --- |
| Rebar Crawler, `JunkSpiderLeg` | The sample Justin approved: an arched thigh and one long hook | Rust brown and faded green, mismatched and worn | None | 15,471 |
| Hull Crawler, `SalvageSpiderLeg` | Square and short, with a flat top and a wide lower end | Farm green with bare steel and straw yellow | None | 15,190 |
| Alley Crawler, `StreetSpiderLeg` | Two thin plates side by side around one big piston | Washed blue and grey with cream marks | None | 17,185 |
| Picket Crawler, `RiotSpiderLeg` | One straight, narrow keel that stands high above the knee | Dark riot blue and steel with a yellow band | None | 15,570 |
| Recon Crawler, `MilitarySpiderLeg` | Three overlapping shells, a square knee guard and a separate plate below it | Desert sand and black with pale blue marks | None | 14,494 |
| Trench Crawler, `SiegeSpiderLeg` | A big cylinder on the thigh, and two shells over a bare spring | Brick red and mud grey with brass | None | 13,312 |
| Warband Crawler, `WarlordSpiderLeg` | The hook swept back over the thigh, with a pair of long fins | Banner red over near black, with pink-red seams | Red Banner | 14,403 |
| Goliath Crawler, `ColossusSpiderLeg` | A huge round guard over the knee, and a pillar under it | Deep blue and stone grey, with lava in the seams | Volcano | 13,368 |
| Plague Crawler, `CataclysmSpiderLeg` | A hammer: a block over the knee, a thin neck, and a block on the ankle | Swamp black and moss, with sick yellow-green seams | Doomsday | 13,627 |
| Last Swarm, `ExtinctionSpiderLeg` | A beast's leg: a round shin with three thorns on its ridge | Amber plates that float around a green core | Reaper | 15,623 |
| Seraph Crawler, `GodSpiderLeg` | Three long smooth leaves | Pale silver plates that float around a warm golden core | Seraph | 15,615 |
| Nightmare Crawler, `ForbiddenSpiderLeg` | Two blades: one goes up from the knee, one back up from the ankle | Black plates with red edges that float around a pale green core | Nightmare | 15,023 |

## Arched

![The twelve arched legs, Junk at the top left to Forbidden at the bottom right](spiderlegs-arched.jpg)

| Part | Design | Colors | Set | Triangles |
| --- | --- | --- | --- | --- |
| Coat Hanger, `JunkArchSpiderLeg` | The sample Justin approved: the thigh hangs over the knee, one scythe below | Patched from grey-blue and rusted plates, worn at every edge | None | 14,451 |
| Crowbar, `SalvageArchSpiderLeg` | A square girder and a stilt with a small cap on the knee | Tool red and bare steel | None | 15,725 |
| Fire Escape, `StreetArchSpiderLeg` | Two rails that run into a pair of long fins | Iron-red paint over dark green steel | None | 17,423 |
| Riot Hook, `RiotArchSpiderLeg` | A slim spear, and a shin that ends in a sting above the knee | Midnight blue and grey with a red band | None | 14,388 |
| Field Tripod, `MilitaryArchSpiderLeg` | Three tiles, and one straight greave | Olive drab with sand marks | None | 14,501 |
| Siege Ladder, `SiegeArchSpiderLeg` | A crane's cylinder, and two blocks over a bare spring | Tarred wood brown and iron with brass | None | 12,707 |
| War Spider, `WarlordArchSpiderLeg` | A pennant on the thigh, and a sickle that stands clear of the bone | Lacquered wine red over black, with brass | Red Banner | 14,630 |
| Crag Walker, `ColossusArchSpiderLeg` | A round hump, and one tall column | Weathered moss stone and slate, with bronze | Living Mountain | 11,929 |
| Richter Stilt, `CataclysmArchSpiderLeg` | Two anvils, a thin neck, and a heavy drop at the ankle | Cracked ocher earth over dark rock | Earthquake | 13,439 |
| Grave Strider, `ExtinctionArchSpiderLeg` | Spines on the thigh, and barbs on the shin | Charcoal and bone plates that float around a ghostly green core | Reaper | 15,589 |
| First Ray, `GodArchSpiderLeg` | A pointed arch with a rose window, [made from scratch](from-scratch.md). The picture still shows the older one | White stone, gold and stained glass | Sunrise | 33,150 |
| Light's End, `ForbiddenArchSpiderLeg` | A thigh broken open over its core, and a shin that has split in two | Pure black with cold violet edges | Event Horizon | 17,477 |

Together 361,222 triangles, with 11 to 15 meshes each. The designs, the colors and the names of the arched legs are Claude's choice.

**Checked:** `lune run models` passes all 24. Every leg stays in its block of 30 x 40 x 12 studs, and no piece hangs loose. The name of each mesh says whether it belongs to the thigh, the shin or the foot.

**In the game:** all 24 are in the shared place since version 175 (backup 166). They bend in the right place there only after `dev` is synced.

**Not done:** nobody has looked at them on a phone or in a full match.

## The second and third design in every rarity

Justin asked for several designs in each rarity on 2026-12-22. These 48 come next to the 24 above, with the same stats, joints and block. Justin approved them the same day. They are in the shared place since version 175 (backup 166). Every hooked leg has a blade of its own and every arched leg a thigh of its own. The other piece may come back in another leg. `HOOKED` and `HIGH` in `models/kit/spiderleg2.py` say which leg has what. The names, colors, designs and sets are Claude's choice.

### Hooked

![Design 2 and 3 of the hooked leg in every rarity](spiderlegs-hooked-2-3.jpg)

[The same 24 in plain grey](spiderlegs-hooked-2-3-grey.jpg).

| Part | Blade | Idea | Set | Triangles | Meshes |
| --- | --- | --- | --- | --- | --- |
| Exhaust Crawler, `JunkSpiderLeg2` | Three bent pipes with collars, held by two clamps | Three bent exhaust pipes in tarnished blue and rust | None | 14,642 | 13 |
| Fender Crawler, `JunkSpiderLeg3` | One wide plate on the upper half. Below it the bone is bare, with a smaller plate from another machine | A beige car fender and a plum panel, both rusting | None | 17,088 | 13 |
| Forklift Crawler, `SalvageSpiderLeg2` | A forklift's mast: a square post that stands straight up at the knee, and a straight leg from it down | Forklift yellow over dark steel, with a straight mast | None | 16,691 | 11 |
| Backhoe Crawler, `SalvageSpiderLeg3` | An excavator's bucket: a wide lower end with three teeth | Digger orange and dirty steel | None | 17,969 | 13 |
| Billboard Crawler, `StreetSpiderLeg2` | Four flat square plates, each one hung over the next | Faded signs in teal and off-white | None | 14,692 | 13 |
| Hubcap Crawler, `StreetSpiderLeg3` | Two big flat discs on the knee, and one thin straight blade between them | Two chrome-grey discs with yellow hubs | None | 17,389 | 11 |
| Truncheon, `RiotSpiderLeg2` | One long round club, thicker toward the ground, with three rings on the grip | Black rubber and grey steel, with a white ring | None | 15,780 | 13 |
| Riot Visor, `RiotSpiderLeg3` | A wide, thin shield that stands clear of the leg | Slate grey with an orange stripe | None | 13,953 | 13 |
| Tread Crawler, `MilitarySpiderLeg2` | Eight short links in a row, like a piece of tank track | Tank green links with bare steel between them | None | 16,268 | 12 |
| Bayonet Crawler, `MilitarySpiderLeg3` | A stock over the knee, and a flat knife fixed under it that runs down past the ankle | Walnut brown and field grey, with a steel knife | None | 14,813 | 11 |
| Mortar Crawler, `SiegeSpiderLeg2` | Two mortar tubes side by side, with flanges at the top | Gunmetal tubes with copper bands | None | 13,979 | 13 |
| Trebuchet Crawler, `SiegeSpiderLeg3` | A slim front, and a heavy square weight on an arm behind the knee | Pale stone and dark timber, with an iron weight | None | 15,197 | 12 |
| Blood Fang, `WarlordSpiderLeg2` | One thick fang, widest above the knee, with three points around its top | Dried blood over black iron, with a crown of spikes | Blood Throne | 14,701 | 13 |
| Night Heron, `WarlordSpiderLeg3` | One tall flat wing on edge, cut into three feathers that point back | Ink blue feathers with grey edges | Night Raid | 17,519 | 14 |
| Cumulus, `ColossusSpiderLeg2` | Three round guards over each other, like piled clouds | Storm blue and pale grey clouds over blue light | Thunderhead | 14,293 | 14 |
| Ice Shelf, `ColossusSpiderLeg3` | A slab of ice: straight, thick, with a sharp ridge and a slanted top | Glacier white-blue over navy stone | Glacier | 14,775 | 14 |
| Tidal Crawler, `CataclysmSpiderLeg2` | Four fins that rise from the ridge, each one curled over the one below | Deep sea teal with foam white crests | Hurricane | 13,442 | 13 |
| Rift Crawler, `CataclysmSpiderLeg3` | One heavy blade that broke across, and the lower half slid out | Dark red rock, split over glowing cracks | Faultline | 12,590 | 14 |
| Icicle Crawler, `ExtinctionSpiderLeg2` | Five crystals that grow up from the ankle, the longest far above the knee | Frosted blue crystals around a cold light | Ice Age | 13,979 | 13 |
| Impact Crawler, `ExtinctionSpiderLeg3` | Big lumps of rock that crowd around a burning core | Charred iron rock around a burning orange core | Meteor | 13,427 | 14 |
| Choir Crawler, `GodSpiderLeg2` | Two tall wings on the flanks, with the light between them | Pearl wings with rose gold inside, and blue light between them | Heaven's Gate | 20,917 | 13 |
| Verdict, `GodSpiderLeg3` | Three broad leaves that open like a fan from the knee, over one narrow blade | White and pale gold leaves in a bright fan | Final Judgment | 14,482 | 13 |
| Doomjaw, `ForbiddenSpiderLeg2` | A black claw that crushes a small world, [made from scratch](from-scratch.md). The picture still shows the older one | Black lacquer, gold and orange fire | World's End | 35,125 | 14 |
| Singularity, `ForbiddenSpiderLeg3` | A shell that turns around the light one and a half times on its way down | A black ribbon that winds around violet light | Event Horizon | 17,574 | 11 |

### Arched

![Design 2 and 3 of the arched leg in every rarity](spiderlegs-arched-2-3.jpg)

[The same 24 in plain grey](spiderlegs-arched-2-3-grey.jpg).

| Part | Thigh | Idea | Set | Triangles | Meshes |
| --- | --- | --- | --- | --- | --- |
| Drainpipe, `JunkArchSpiderLeg2` | Two pipes from different machines, side by side, one longer than the other | Two odd pipes in mustard and rust, with green collars | None | 17,507 | 14 |
| Trolley Strider, `JunkArchSpiderLeg3` | Four bent bars held by three square clamps, and a loose hose | Bent bars in chalky pink and grey, with yellow clamps | None | 21,830 | 14 |
| Jib Strider, `SalvageArchSpiderLeg2` | A crane's jib: two beams with a zigzag of struts between them | A crane's jib in worn red lead | None | 16,809 | 12 |
| Dig Arm, `SalvageArchSpiderLeg3` | An excavator's boom: a deep plate over the hip that bends and thins out toward the knee | Digger green with bare steel and an orange tip | None | 13,744 | 11 |
| Market Awning, `StreetArchSpiderLeg2` | Corrugated sheet: five ridges side by side that hang over the knee | Striped sheet in green and cream | None | 15,020 | 12 |
| Nitro Strider, `StreetArchSpiderLeg3` | A thin round pole that carries one wide, flat bowl over the knee | A lamp post in deep teal with brass | None | 16,076 | 13 |
| Long Baton, `RiotArchSpiderLeg2` | One smooth tapered pole that points past the knee | Dark navy with chrome rings and a lime band | None | 14,688 | 12 |
| Phalanx, `RiotArchSpiderLeg3` | Two flat shields that lock together at a kink in the middle | Grey shields with a red stripe | None | 14,748 | 13 |
| Caterpillar, `MilitaryArchSpiderLeg2` | Eight short tiles along the arch and over the knee | Khaki tiles over black rubber | None | 18,542 | 13 |
| Ammo Strider, `MilitaryArchSpiderLeg3` | A square ammunition box strapped on a bare thigh | Two crates in olive and tan, with white straps | None | 19,076 | 13 |
| Road Roller, `SiegeArchSpiderLeg2` | Three heavy rollers across the thigh, each one bigger, in a square frame | Worn steel drums in a yellow frame | None | 17,208 | 13 |
| Girder Strider, `SiegeArchSpiderLeg3` | A steel beam: a wide top, a wide bottom, and a thin web with holes for the pins | Raw rust-red beam with dark rivets | None | 15,216 | 14 |
| Lion Rider, `WarlordArchSpiderLeg2` | A ridge with four pairs of long tufts that lie back over the hip | Tawny fur over black, with green light | Beastmaster | 22,957 | 15 |
| War Tusk, `WarlordArchSpiderLeg3` | Two long tusks that grow from the hip and pass the knee on both sides | Ivory tusks on a black and red thigh | Elephant Guard | 19,339 | 14 |
| Ziggurat, `ColossusArchSpiderLeg2` | Four square blocks, each one higher than the last, up to the knee | Sandstone blocks and bronze over golden light | Titan | 14,293 | 15 |
| Caldera Strider, `ColossusArchSpiderLeg3` | A mountain over the knee, with light in its open top | Basalt mountain with lava in its mouth | Volcano | 12,597 | 14 |
| Wildfire, `CataclysmArchSpiderLeg2` | Three tongues that lick along the thigh and curl up at the end | Smoke black and crimson tongues over a pink fire | Firestorm | 14,091 | 13 |
| Twister, `CataclysmArchSpiderLeg3` | A shell that winds twice around the thigh, wide at the hip and thin at the knee | Storm grey bands that wind around cold light | Hurricane | 22,865 | 13 |
| Whale Fall, `ExtinctionArchSpiderLeg2` | Six bent ribs around the light, from a spine on top | Chalk ribs and sea-stained bone around amber light | Fossil | 18,951 | 12 |
| Glacier Spider, `ExtinctionArchSpiderLeg3` | A row of tall crystals that lean toward the knee, the tallest in the middle | Pale ice crystals over blue light | Ice Age | 17,153 | 14 |
| Open Hand, `GodArchSpiderLeg2` | One very broad leaf that falls down on both sides of the bone | Soft ivory and sage leaves over mint light | Pilgrim | 18,891 | 14 |
| Archangel, `GodArchSpiderLeg3` | A slim ridge, and on both sides three feathers that open toward the knee | White feathers with silver tips, over sky blue light | Heaven's Gate | 22,913 | 15 |
| Eleventh Hour, `ForbiddenArchSpiderLeg2` | Two long cones that nearly meet in the middle, where the light shows | Black cones with blood red light in the gap | Zero Hour | 17,646 | 13 |
| Banned Verse, `ForbiddenArchSpiderLeg3` | The arch has burst into five pieces that hang further apart toward the knee | Black shards that burst away from magenta light | Forbidden Knowledge | 15,737 | 13 |

Together 789,219 triangles in 627 meshes. `lune run models` passes all 48, every leg stays in its block and nothing is loose. Nobody has looked at them on a phone or in a full match yet.
