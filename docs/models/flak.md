# The twelve flak guns, as a Robocraft blend

Claude rebuilt these on 2026-12-22 with Claude Opus 5.6, in the look that Justin chose from [this comparison](part-remakes.jpg) on 2026-12-21 ("Looks good"). They replace the twelve from 2026-12-20 and keep the part ID, size, style and stats. The themes are Claude's choice, and Lightkeeper keeps the lighthouse it already had.

![The twelve before and the new twelve](flak-old-new.jpg)

**What they share:** 12 wide, 14 high, 30 deep, with the pivot in the middle and the bearing on the left. A black core with one light strip on both sides, two calm shells, and the clutch on the cheek that players see. All of that comes from `models/kit/flak.py`. The barrels end 15 studs in front of the pivot. Grades 1 to 3 have no light, so their strips are bare metal or paint. Nothing moves inside the model.

| Style | What shows it | Middles of the barrels (right, up) | Bore |
| --- | --- | --- | --- |
| Plain | Twin barrels, and a rack with rounds | ±2.3, 0 | 1.7 |
| Airburst | Two fat barrels and fat rounds | ±2.65, 0 | 2.5 |
| Pom-pom | Four short barrels, and two belts | ±2.1, ±2.15 | 1.44 |
| High angle | Two long, thin barrels and a ring sight | ±2, 0 | 1.0 |

**Each one has a world of its own.** Every photo is CC BY. None of the references comes from our own build code.

| Part, with its sheet | Style | Theme | Reference | Glow | Triangles | Before |
| --- | --- | --- | --- | --- | --- | --- |
| [Bottle Rocket](flak/JunkFlak.jpg), `JunkFlak` | Plain | Two glass bottles dug out of a tip are the barrels, and a bottle crate holds the rounds | [Antique bottles we dug!](https://www.flickr.com/photos/witcheemumbles/11340044266) | None | 11,834 | 25,362 |
| [Fireworks Stand](flak/SalvageFlak.jpg), `SalvageFlak` | Airburst | A round fairground stall, with three fat fireworks in a row and the tallest in the middle | [Hotel De Ville Merry-Go-Round](https://www.flickr.com/photos/jasoncartwright/16225613) | None | 14,912 | 17,056 |
| [Pigeon Chaser](flak/StreetFlak.jpg), `StreetFlak` | High angle | The water tank of a city roof, with spikes everywhere a pigeon could sit | [Lucky Strike Water Tower](https://www.flickr.com/photos/yeungb/9593621535) | None | 14,310 | 20,070 |
| [Flare Gun](flak/RiotFlak.jpg), `RiotFlak` | Pom-pom | A traffic signal with four lamps, and every lamp is a barrel. It is always red | [Traffic Light in Jersey City, NJ](https://www.flickr.com/photos/rainrannu/953301179) | Strip, lenses, button, rear light | 16,416 | 25,374 |
| [Skywatch](flak/MilitaryFlak.jpg), `MilitaryFlak` | High angle | The back half of an old bomber: a riveted hull, a tail, and a glass turret that looks up | [B17 Flying Fortress](https://www.flickr.com/photos/tolomea/4858047935) | Strip, turret | 15,974 | 17,600 |
| [Arrow Storm](flak/SiegeFlak.jpg), `SiegeFlak` | Pom-pom | A great crossbow stands upright between four barrels, and its bolts wait in bundles | [Ivory-inlaid crossbow](https://www.flickr.com/photos/27467248@N07/3993283635) | Strip, rear slot | 16,726 | 23,840 |
| [Vulture's Bane](flak/WarlordFlak.jpg), `WarlordFlak` | Airburst | A longship carries the gun: lapped planks, a row of shields, and a serpent for a prow | [Viking ship](https://www.flickr.com/photos/luigi_and_linda/5404794736) | Strip, eyes, stern | 15,314 | 20,660 |
| [Cloudbreaker](flak/ColossusFlak.jpg), `ColossusFlak` | Plain | A storm in a caged glass ball feeds two short barrels with copper springs. In the picture, the approved preview is on the left and the game model on the right | [Thunderhead, approved by Justin](../references/new-parts/README.md) | The storm | 35,302 | 21,754 |
| [Meteor Shower](flak/CataclysmFlak.jpg), `CataclysmFlak` | Pom-pom | Lava cooled into six-sided columns around four barrels, and it is still hot between them | [Lava columns and sea stacks](https://www.flickr.com/photos/benhusmann/4619654631) | Strip, cracks, rings on the barrels | 14,932 | 30,576 |
| [Empty Sky](flak/ExtinctionFlak.jpg), `ExtinctionFlak` | High angle | The skeleton of a snake is wound around the breech and still looks up along the barrels | [Snake Skeleton, San Diego Zoo](https://www.flickr.com/photos/raybouk/8342413274) | Strip, eyes, rear light | 26,100 | 21,786 |
| [Lightkeeper](flak/GodFlak.jpg), `GodFlak` | Plain | A lighthouse stands on its rock behind the barrels, and its lamp never goes out | [Kinnaird Head Old Lighthouse](https://www.flickr.com/photos/davidcjones/15934796930) | Strip, lens, windows | 17,079 | 33,880 |
| [Icarus](flak/ForbiddenFlak.jpg), `ForbiddenFlak` | Airburst | A raven with its wings folded back, and the sun has set its feathers on fire | [Raven](https://www.flickr.com/photos/sektordua/226227989) | Strip, feather tips, eyes, rings on the barrels | 16,056 | 24,792 |

Together 195,955 triangles instead of 282,750. Empty Sky is the only one that has more than before, because of its ribs.

**Counts and joints:**

- **Bottle Rocket:** 2 big bottles, 2 paper labels, 2 wire ties, 1 crate with 3 boards on each side, 6 small bottles. The bottles are tied to the front of the core. The crate hangs on its back.
- **Fireworks Stand:** 2 barrels with 3 spiral stripes each, 1 round deck with a skirt of 24 strips, 3 steps, 3 big fireworks, 4 small rockets on sticks. The deck hangs under the back of the core, and the fireworks stand on the steps.
- **Pigeon Chaser:** 1 tank of 22 boards and 4 hoops, 1 roof of 12 sheets, 4 legs, 1 ladder, 36 spikes, 1 ring sight. The tank stands on its legs behind the core.
- **Flare Gun:** 4 lenses with hoods, 1 black board, 1 switch box, 2 belts of 7 flares, 1 push button. The signal head sits on the front of the core, and the switch box on its back.
- **Skywatch:** 1 hull with 4 ribs, 1 fin, 2 tail wings, 1 turret with 8 bars, 2 cooling jackets with 24 holes each, 1 ring sight. The hull closes the back of the core. The turret sits on top.
- **Arrow Storm:** 1 bow, 1 string, 1 stock, 4 barrels, 2 bundles of 3 bolts, 2 belts of 6 rounds, 6 ivory diamonds. The bow is bound to the stock, and the stock grows out of the core.
- **Vulture's Bane:** 5 planks on each side, 6 shields, 1 curled stern, 1 prow, 3 fat rounds on deck, 2 barrels. The hull closes the back of the core. The prow stands between the barrels.
- **Cloudbreaker:** 1 storm in a cage of 6 ribs and 2 plates, 1 housing in 4 plates, 16 shells on 2 racks, 2 barrels with 1 spring, 2 collars and 1 flash cone each. The housing carries the cage behind it and the barrels in front.
- **Meteor Shower:** 74 columns, 4 barrels, 3 loose rocks, 2 belts of 6 rounds. The columns grow out of the core at both ends.
- **Empty Sky:** 1 spine of about 90 vertebrae, about 170 ribs, 1 skull with 2 jaws, 1 drum, 1 ring sight, 2 barrels. The coils lie on the drum. The neck runs over the top and bends down to the front, and the ring sight stands free above it.
- **Lightkeeper:** 1 tower with 4 round windows, 9 rocks, 1 gallery with 16 posts, 1 lens, 1 dome with 8 ribs, 4 rounds, 2 barrels. The tower stands behind the core. The rounds lie on top.
- **Icarus:** 2 wings of 17 feathers, 1 tail of 5, 1 head with an open beak, 6 claws, 2 fat rounds, 2 barrels. The body lies over the back of the core, and the claws hold the barrels.

**Checked:** `lune run models` passes all twelve. Every piece touches the gun with and without `Detail`. Rays down every barrel and forward from the muzzle hit nothing. Every label on the sheets points at a spot that a ray from the camera hits on that piece.

**Not done:** nobody has seen them in Studio or on a phone yet.
