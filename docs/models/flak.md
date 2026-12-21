# The twelve flak guns

Claude made these on 2026-12-20 for D60 and D70 of the [handoff](../HANDOFF.md), from the shared kit. Nobody has seen them in Studio. The spec is in words, because Claude can't make reference images here. The shapes and the exact glow colors are Claude's choice.

**All twelve:** 12 wide, 14 high, 30 deep, with the pivot in the middle. The bearing is on the left, where the gun mounts, and the bolted clutch is on the right. The barrels point straight ahead and end 15 studs in front of the pivot. Under every gun is an arc of teeth that would raise the barrels: it shows that the gun is made for the sky. Nothing moves inside the model.

| Style | What shows it | Middles of the barrels (right, up) | Bore |
| --- | --- | --- | --- |
| Plain | Twin barrels with cooling rings, and a rack with four shells | ±2.3, 0 | 1.7 |
| Airburst | Two fat barrels with wide brakes, and two fat shells on each side | ±2.65, 0 | 2.5 |
| Pom-pom | Four short barrels with cones, and two belts over the breech | ±2.1, ±2.15 | 1.44 |
| High angle | Two long, thin barrels and a ring sight | ±2, 0 | 1.0 |

**Shared meshes:** the guns of one style have the same `Hardware`, and all of one style share `Secondary`. So the twelve need 50 different meshes instead of 69, and six of the 50 are personal lights. `base()` in `models/kit/flak.py` makes the shared part, so don't add anything else to those two channels.

| Part | Style | What tells it apart | Glow | Triangles | Without `Detail` |
| --- | --- | --- | --- | --- | --- |
| Bottle Rocket, `JunkFlak` | Plain | Patched pipes, and two bottle rockets strapped to each side | None | 25,362 | 17,456 |
| Fireworks Stand, `SalvageFlak` | Airburst | A market stall: a striped awning over a counter of firework tubes | None | 17,056 | 11,080 |
| Pigeon Chaser, `StreetFlak` | High angle | Bird spikes on the roof and the barrels, and a weather vane | None | 20,070 | 11,014 |
| Flare Gun, `RiotFlak` | Pom-pom | The barrels go through a riot shield, with a row of flares on each side | Two flares behind bars on each side | 25,374 | 19,564 |
| Skywatch, `MilitaryFlak` | High angle | A wide rangefinder across the breech, with an eye at each end | A small lamp behind bars on each side | 17,600 | 9,454 |
| Arrow Storm, `SiegeFlak` | Pom-pom | Arrows strapped to both sides, and a bow that stands between the barrels | A small light behind bars under the breech | 23,840 | 19,210 |
| Vulture's Bane, `WarlordFlak` | Airburst | A ring of ten talons around the barrels, and a vulture's neck and beak on the roof | The tips of the talons, dull green | 20,660 | 15,826 |
| Cloudbreaker, `ColossusFlak` | Plain | Cast blocks like cliffs, and a wedge between the barrels | The wedge, hard white | 21,754 | 14,740 |
| Meteor Shower, `CataclysmFlak` | Pom-pom | Torn plates at the front, and the rocks that tore them stuck in the sides | The four mouths, each with three frozen streaks behind it, teal | 30,576 | 22,528 |
| Empty Sky, `ExtinctionFlak` | High angle | A spine with ribs around the breech, wing bones along the barrels and a bird's skull below | The inner rim of the ring sight, pale gray | 21,786 | 18,266 |
| Lightkeeper, `GodFlak` | Plain | A lighthouse lantern room on the back: railed gallery, Fresnel lens, red cone roof. Worn: chipped layered plates, welded patches, bare recoil pistons and hoses | The lens, warm gold | 33,880 | 19,376 |
| Icarus, `ForbiddenFlak` | Airburst | Broken wings of slate, and wax that runs down the barrels | The wax, amber | 24,792 | 18,854 |

**Where the personal effects go**, in studs from the pivot (right, front, up):

| Part | Place |
| --- | --- |
| Vulture's Bane | The middle of the ring at (0, 13, 0). The talons stand on an oval with a radius of 5.4 across and 4.6 up |
| Cloudbreaker | The wedge from (0, 5.2, 0) to its point at (0, 14.2, 0), up to 3 studs above and below |
| Meteor Shower | The four mouths at (±2.1, 14.5, ±2.15). The streaks run back for up to 6.4 studs |
| Empty Sky | The middle of the ring at (0, −3, 5.4), with a radius of 1 |
| Lightkeeper | The middle of the lens at (0, −2.2, 5.4), with a radius of 1.85 |
| Icarus | Along the top of each barrel, from (±2.65, 7.2, 1.7) to (±2.65, 14.3, 2.3) |

**Checked by machine:**

- The build script: the size, the meshes and loose pieces.
- 81 rays down each barrel, from inside the bore to 60 studs past it, and 81 from the middle of the front, where the `Muzzle` is. Nothing is in the way. On the pom-pom and high angle guns the rays start 5 studs inside the mouth, because the plate that holds the barrels closes the bore behind that.

**Not checked:** `lune run models`, and how they look in Studio.

![All twelve from the front right](flak-quarter.jpg)

![All twelve from the left](flak-left.jpg)

![All twelve from the front](flak-front.jpg)

![All twelve from the back](flak-back.jpg)

**The line-up:** [eight guns in the same gray](flak-lineup.jpg), in a mixed order. The [key](flak-lineup-key.md) is in its own file.
