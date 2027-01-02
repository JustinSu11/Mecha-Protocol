# The twelve quadruped legs, each with its own design

**Rebuilt since 2026-12-24.** [The rebuilt guns and legs](rebuilt.md) shows which ones look different now.

Claude rebuilt these on 2026-12-22, after Justin asked for a design of its own for every part of a type ([the rule](../references/mech-look/README.md#twelve-different-designs-in-every-type)). The set before it had one shape in twelve colors. Justin said they are fine and asked for one change: a pointed foot, like on the spider legs, instead of the broad one. That change is in here.

![The twelve legs, Junk at the top left to Forbidden at the bottom right](quadlegs.jpg)

[The same twelve in plain grey](quadlegs-grey.jpg) show that the shape alone tells them apart. These are test renders in Blender. The game draws the flames, sparks, shards and rings from `src/shared/Auras.luau`, so they will look somewhat different there.

What all twelve share: the joints of [the row Justin approved](../references/mech-look/README.md), the black machinery, a heavy lower leg and one sharp point as the foot. What differs: the thigh, the shin, and one of five kinds of point. Three are those of the spider legs, half again as large, and the spike and the spear head are new. `DESIGNS` in `models/kit/quadleg.py` says which leg has what. Everything is built at the size of the row and then scaled evenly to 43 / 60 of it. The block is 40 x 43 x 18 studs. IDs, names, styles and stats stay.

| Part | Design | Colors | Set | Triangles | Meshes |
| --- | --- | --- | --- | --- | --- |
| Sawhorse, `JunkQuadLeg` | Two boards that spread toward the ground, with crossbars. One has lost its top | Rust and blue, mismatched | None | 19,880 | 13 |
| Scaffold Leg, `SalvageQuadLeg` | Square sleeves on four bare tubes | Site yellow and bare steel | None | 16,321 | 13 |
| Fire Hydrant, `StreetQuadLeg` | A round barrel with a domed cap over the knee | Hydrant red, pale cap, brass | None | 18,214 | 13 |
| Roadblock, `RiotQuadLeg` | One flat shield, wider than the rest of the leg | Barrier white and orange | None | 15,255 | 13 |
| Blast Wall, `MilitaryQuadLeg` | Three sloped skirts over each other | Olive and bone | None | 14,296 | 13 |
| Siege Tower, `SiegeQuadLeg` | Two bare rams between a knee block and one enormous block over the ankle | Slate blue, mud brown and oxblood | None | 15,501 | 13 |
| War Elephant, `WarlordQuadLeg` | A thick round column with a brow over the knee and a wide ear on each side | Near black, red and orange light | Elephant Guard | 14,987 | 12 |
| Hanging Mountain, `ColossusQuadLeg` | A mountain with snow, pines and falling water, [made from scratch](from-scratch.md). The picture still shows the older one | Rock, snow and teal light | Living Mountain | 24,894 | 13 |
| Tectonic Leg, `CataclysmQuadLeg` | Heavy blocks that slid to the left and right of each other | Black basalt and red light | Faultline | 15,122 | 14 |
| Mammoth Leg, `ExtinctionQuadLeg` | Long layers that hang down over each other and get wider toward the ground | Bone, leather brown and ice blue light | Ice Age | 19,906 | 13 |
| Floating Temple, `GodQuadLeg` | The leg of the approved row, on a point | White, gold and bright blue light | Heaven's Gate | 17,618 | 13 |
| Fifth Horseman, `ForbiddenQuadLeg` | A scythe that sweeps far back over the thigh, and one thin blade in front | Black, bone and green light | Nightmare | 16,001 | 12 |

Together 199,070 triangles in 155 meshes. The designs are Claude's choice.

**Checked:** `lune run models` passes all twelve. Every leg stays inside its block and nothing is loose. The name of each mesh says whether it belongs to the thigh, the shin or the foot.

**In the game:** these twelve and the 24 below are in the shared place since version 206, 2026-12-22 (backup 201). They stand right there only after `dev` is synced.

**Not done:** nobody has looked at them on a phone or next to 31 other mechs yet.

## The second and third designs

Justin asked on 2026-12-22 for several designs in each grade ([the rules](../design/parts.md#several-designs-in-each-grade)). These 24 have the joints, the block, the pointed feet and the stats of the first twelve. Every one has a shin of its own. Justin approved them the same day. `models/kit/quadleg2.py` builds them.

![The second and third designs](quadlegs-2-3.jpg)

[The same 24 in plain grey](quadlegs-2-3-grey.jpg).

| Second design | Shin | Colors | Set | Triangles | Meshes |
| --- | --- | --- | --- | --- | --- |
| Radiator Leg, `JunkQuadLeg2` | Seven thick ribs on two pipes, like a cast radiator | Faded green ribs on rusty pipes | None | 21,077 | 13 |
| Shock Tower, `SalvageQuadLeg2` | One huge coil spring between two cups | A red coil between two pale cups | None | 36,109 | 13 |
| Dumpster, `StreetQuadLeg2` | A tub: wide at the top under a thick lip, narrow at the ankle, with ribs down the front | A green tub with a yellow lip | None | 17,270 | 13 |
| Door Breaker, `RiotQuadLeg2` | A ram for doors: a long round bar with a heavy flat head that sticks out high over the knee | A black ram with a white head and yellow bands | None | 18,162 | 13 |
| Reactive Armor, `MilitaryQuadLeg2` | Two columns of thick square bricks on a sloped plate, like the add-on armor of a tank | Sand and tan bricks on a black plate | None | 19,124 | 11 |
| Portcullis, `SiegeQuadLeg2` | Five long bars with sharp ends behind three heavy crossbeams | Iron grey beams and an oak one | None | 15,102 | 13 |
| Nightstalker, `WarlordQuadLeg2` | Three long knives on each side that sweep up and back past the knee | Midnight knives with indigo light | Night Raid | 19,791 | 13 |
| Basalt Column, `ColossusQuadLeg2` | Seven six-sided columns of different lengths, pressed around the light | Charcoal columns around lava | Volcano | 14,923 | 14 |
| Backdraft, `CataclysmQuadLeg2` | Seven tongues that climb from the ankle, each one curled at its tip | Wine red tongues with hot pink light | Firestorm | 15,738 | 13 |
| Rib Vault, `ExtinctionQuadLeg2` | A spine down the front and six pairs of ribs that close around the light | Old bones around amber light | Fossil | 26,162 | 13 |
| Daybreak, `GodQuadLeg2` | Half a sun that rises over the knee: a bright arc under five thick plates, and one narrow blade below | A white and gold arc over a yellow light | Sunrise | 19,891 | 13 |
| Broken Crown, `ForbiddenQuadLeg2` | Seven thin blades that rise from the ankle and open around the light like a broken crown | Black iron blades around dark red light | World's End | 16,316 | 13 |

| Third design | Shin | Colors | Set | Triangles | Meshes |
| --- | --- | --- | --- | --- | --- |
| Boiler Leg, `JunkQuadLeg3` | A fat tank over the knee. Below it the leg is bare, down to a plate from another machine | A sooty copper tank over a scrap blue plate | None | 18,610 | 12 |
| Lattice Boom, `SalvageQuadLeg3` | An open square tower: four posts with braces between them | A safety yellow tower with grey ends | None | 17,730 | 13 |
| Front Steps, `StreetQuadLeg3` | Five square steps that climb out from the knee to the ankle, each with a lip on its edge | Blue and pale steps with an orange edge | None | 20,264 | 13 |
| Picket Line, `RiotQuadLeg3` | Four broad boards across two rails, with open gaps between them | White and blue boards | None | 16,331 | 12 |
| Landing Craft, `MilitaryQuadLeg3` | The bow of a boat: a deep sharp keel, with a rail along each side | A grey hull with a sand rail | None | 16,209 | 13 |
| Forge Block, `SiegeQuadLeg3` | An enormous block on top, a narrow waist, and a broad base | A rust red block on a pale waist | None | 16,409 | 13 |
| Ridgeback, `WarlordQuadLeg3` | A broad back with six spines along its ridge, the longest over the knee | Dark hide green with bone spines | Beastmaster | 18,916 | 14 |
| Hoplite, `ColossusQuadLeg3` | A great round shield over the knee, and a slim greave below it | A bronze shield and greave with a deep blue band | Titan | 17,853 | 13 |
| Cyclone, `CataclysmQuadLeg3` | A band that winds around the light twice, wide over the knee and narrow at the ankle | Sea grey bands around pale light | Hurricane | 21,958 | 13 |
| Last Ember, `ExtinctionQuadLeg3` | A burnt shell of big crooked slabs. The heat only shows in the cracks between them | Burnt black slabs over glowing heat | Ashfall | 17,114 | 14 |
| Stone Tablets, `GodQuadLeg3` | Two tall flat slabs with round tops, and the light standing between them | Pale marble with gold inlays | Final Judgment | 19,420 | 11 |
| Blind Eye, `ForbiddenQuadLeg3` | One tall crescent in front and a pair of them behind. They meet at both ends, and the light hangs in the gap | Violet black crescents around a cold light | Event Horizon | 12,341 | 13 |

Together 452,820 triangles in 309 meshes. The designs, names, colors and sets are Claude's choice. `lune run models` passes all 24, every leg stays inside its block and nothing is loose.
