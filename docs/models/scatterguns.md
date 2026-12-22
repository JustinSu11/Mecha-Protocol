# The twelve shotguns

Claude built these on 2026-12-22, in [the approved look](../references/mech-look/README.md). The game calls them scatterguns. They replace the twelve Robocraft blends from the day before. IDs, names, sizes, styles and stats stay.

Justin turned down two samples first: one looked like a rocket pod ("more shotgun-esque"), and one had a stock and looked like something a person holds. The third one has no stock and is bolted to the side of the mech, and Justin said "Looks good". Then came all twelve, each with a design of its own, as Justin asked. The [twelve plain legs](../references/mech-look/README.md) set how different they have to be.

![The approved sample, on one of our mechs](scatterguns-on-a-mech.jpg)

![The twelve in color](scatterguns-color.jpg)

![The same twelve in plain grey](scatterguns-grey.jpg)

**What they share:** 12 wide, 10 high and 24 deep, with the pivot in the middle and the muzzle at the front. A big black plate with four bolts on both sides holds the gun to the mech. The finish comes from the grade: patched and chipped at the bottom, glowing seams from Warlord up, floating plates over a bright core from Extinction up. `models/kit/scatter.py` has the shared pieces.

**What each one has for itself:** its housing, its barrel, its mouth and how it is fed.

| Part, with its sheet | Style | Design | Glow | Triangles |
| --- | --- | --- | --- | --- |
| [Bucket of Bolts](scatterguns/JunkScattergun.jpg), `JunkScattergun` | Plain | A pump shotgun with a pierced heat shield, in rust and mismatched blue. | None | 12,777 |
| [Hail Mary](scatterguns/SalvageScattergun.jpg), `SalvageScattergun` | Blunderbuss | One huge bell on a low box, held by two straps, with its shells lying across the roof. | None | 10,003 |
| [Street Sweeper](scatterguns/StreetScattergun.jpg), `StreetScattergun` | Choke | An over and under. Two slim barrels stand on top of each other in a tall, narrow housing. | None | 11,831 |
| [Dispersal Order](scatterguns/RiotScattergun.jpg), `RiotScattergun` | Auto | A square barrel jacket over two drums that hang side by side. | Strips | 10,630 |
| [Trench Broom](scatterguns/MilitaryScattergun.jpg), `MilitaryScattergun` | Choke | A long barrel with a heavy choke ring and two recoil cylinders, in olive and bone. | Strips | 11,451 |
| [Grapeshot](scatterguns/SiegeScattergun.jpg), `SiegeScattergun` | Plain | A stubby siege gun. Its barrel steps down in rings, and two thick recoil tubes sit on its shoulders. | Strips | 10,932 |
| [Rabble Rouser](scatterguns/WarlordScattergun.jpg), `WarlordScattergun` | Auto | A drum gun with a pierced heat shield, near black red with pink light in its seams. | Seams | 12,563 |
| [Rockslide](scatterguns/ColossusScattergun.jpg), `ColossusScattergun` | Blunderbuss | A wide, flat mouth like the bucket of a digger, on a broad housing. | Seams | 8,304 |
| [Shrapnel Storm](scatterguns/CataclysmScattergun.jpg), `CataclysmScattergun` | Auto | A giant revolver. Its six chambers turn under a finned barrel. | Seams | 11,789 |
| [Bone Rain](scatterguns/ExtinctionScattergun.jpg), `ExtinctionScattergun` | Plain | Two long bone plates float along one fat barrel like jaws, over two shell tubes. | Core | 9,868 |
| [Thunderclap](scatterguns/GodScattergun.jpg), `GodScattergun` | Blunderbuss | Two flared barrels in white marble and gold, floating around a yellow light. | Core | 10,761 |
| [Zero Hour](scatterguns/ForbiddenScattergun.jpg), `ForbiddenScattergun` | Choke | Four long blades close around a bare red barrel and squeeze it into a choke. | Core | 10,946 |

Together 131,855 triangles.

**References:** real shotguns and mechs that carry one. A [pump shotgun](https://www.flickr.com/photos/peosoldier/4639041243), an [over and under](https://www.flickr.com/photos/st33vo/6099656765) and a [drum magazine](https://www.flickr.com/photos/rusty_clark/9863309613), all CC BY, and the store screenshots of [Armored Core VI](https://store.steampowered.com/app/1888160) and [Titanfall 2](https://store.steampowered.com/app/1237970). Nothing is copied from them.

**Effects:** from Warlord up, `src/shared/Auras.luau` puts the effect of [its set](../references/effects/sets.md) over the housing, behind the barrel. The pictures of the twelve leave it out.

**Checked:** `lune run models` passes all twelve. Every piece touches the gun with and without `Detail`, and only plates that float on purpose don't. Claude compared the twelve in plain grey and changed the ones that shared a body.

**Not done:** nobody has seen them in Studio or on a phone yet.
