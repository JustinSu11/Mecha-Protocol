# The 24 spider legs, each with its own design

Claude built these on 2026-12-22. Justin saw one hooked and one arched spider leg, wants both in every grade, and wants every part of a type to have its own design. Hooked and arched legs of one grade have the same stats and styles. Only the looks differ.

What each shape shares: the joints in `LegSkin.SHAPES`, one black knee, a black ankle and one sharp tip. What differs: the thigh, the blade and the point. `HOOKED` and `HIGH` in `models/kit/spiderleg.py` say which leg has what. The base is [Mech Revolution's spider leg](../references/mech-look/README.md#spider-legs).

[All 24 in plain grey](spiderlegs-grey.jpg) show that the shape alone tells them apart. These are test renders in Blender. The flames, sparks, shards and rings aren't in the models. The game draws them in code from the part's [set](../references/effects/sets.md), so they will look somewhat different there.

## Hooked

![The twelve hooked legs, Junk at the top left to Forbidden at the bottom right](spiderlegs-hooked.jpg)

| Part | Design | Colors | Set | Triangles |
| --- | --- | --- | --- | --- |
| Rebar Crawler, `JunkSpiderLeg` | The sample Justin approved: an arched thigh and one long hook | Rust brown and faded green, mismatched and worn | None | 15,471 |
| Rake Crawler, `SalvageSpiderLeg` | Square and short, with a flat top and a wide lower end | Farm green with bare steel and straw yellow | None | 15,190 |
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
| First Ray, `GodArchSpiderLeg` | A halo of plates over the thigh, and a long veil behind the shin | Ivory and gold plates that float around a yellow core | Sunrise | 20,082 |
| Light's End, `ForbiddenArchSpiderLeg` | A thigh broken open over its core, and a shin that has split in two | Pure black with cold violet edges | Event Horizon | 17,477 |

Together 361,222 triangles, with 11 to 15 meshes each. The designs, the colors and the names of the arched legs are Claude's choice.

**Checked:** `lune run models` passes all 24. Every leg stays in its block of 30 x 40 x 12 studs, and no piece hangs loose. The name of each mesh says whether it belongs to the thigh, the shin or the foot.

**In the game:** all 24 are in the shared place since version 175 (backup 166). They bend in the right place there only after `dev` is synced.

**Not done:** nobody has looked at them on a phone or in a full match.
