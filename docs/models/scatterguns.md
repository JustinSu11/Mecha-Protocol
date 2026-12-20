# The twelve scatterguns

Claude made these on 2026-12-19 for D57 and D70 of the [handoff](../HANDOFF.md). They replace the first four from Danny's agent. Nobody has seen them in Studio.

**All twelve:** 12 wide, 10 high, 24 deep, with the pivot in the middle and the muzzle at the front. The bearing is on the left and the clutch on the right, as on the railguns. Every mouth shows eight open bores, one for each pellet. Nothing moves inside the model. The shared pieces are in `models/kit/scattergun.py`.

**The four styles from across the arena:** a plain one has a wide mouth, a choke gets narrower toward the muzzle, an auto has a drum under the barrel, and a blunderbuss ends in a round bell.

| Part | Style | What tells it apart | Glow | Triangles | Without `Detail` |
| --- | --- | --- | --- | --- | --- |
| Bucket of Bolts, `JunkScattergun` | Plain | A bucket full of bolts on top feeds it. The mouth is a dumper chute | None | 16,582 | 7,220 |
| Hail Mary, `SalvageScattergun` | Blunderbuss | A hammered bell on four rods, a pressure tank at the back | None | 14,570 | 8,308 |
| Street Sweeper, `StreetScattergun` | Choke | Three steps to the muzzle, and steel brushes under it | None | 14,136 | 8,104 |
| Dispersal Order, `RiotScattergun` | Auto | Riot shields on the sides, a square barrel over the drum | A slit of 2.2 studs behind bars on each side, blue | 16,076 | 7,000 |
| Trench Broom, `MilitaryScattergun` | Choke | A heat shield of ribs, a duckbill, a pump on two rods | A small amber light on the roof | 12,724 | 7,262 |
| Grapeshot, `SiegeScattergun` | Plain | A thick cast ring, and iron balls in a cage on the roof | Two small amber lights at the back | 19,798 | 12,764 |
| Rabble Rouser, `WarlordScattergun` | Auto | A war megaphone with a crown of five blades and two horns, and the drum shows below it | The grille around the megaphone, yellow | 19,830 | 12,552 |
| Rockslide, `ColossusScattergun` | Blunderbuss | Boulders jammed behind a cage of bars | The seams between the boulders, orange | 16,141 | 10,893 |
| Shrapnel Storm, `CataclysmScattergun` | Auto | The shroud burst open, and the drum has a gap | The splinters in it and the spindle in the drum, red | 17,758 | 11,744 |
| Bone Rain, `ExtinctionScattergun` | Plain | Two armored jaws, and a neck of vertebrae and ribs | The teeth, chalk white | 18,686 | 13,566 |
| Thunderclap, `GodScattergun` | Blunderbuss | Two armored hands hold the bell, and a halo in four pieces floats behind it | The palms and the knuckles, pale gold | 29,112 | 24,772 |
| Zero Hour, `ForbiddenScattergun` | Choke | Black blades close over the barrel, none of the same length | One red lamp in a broken dome | 16,262 | 10,126 |

The glows of grades 7 to 12 follow [parts.md](../references/effects/parts.md). The exact colors are Claude's choice.

![All twelve from the front right](scatterguns-quarter.jpg)

![All twelve from the front left](scatterguns-left.jpg)

![All twelve from the front](scatterguns-front.jpg)

![All twelve from behind](scatterguns-back.jpg)

**The line-up:** [eight guns in the same gray](scatterguns-lineup.jpg), two of them railguns. The [key](scatterguns-lineup-key.md) is in its own file.

**Checked by the build script:** the block, the number of meshes, and that every piece touches the gun, with and without `Detail`. Only the halo of Thunderclap floats, on purpose.

**Not done:**

- `lune run models` hasn't run on them, because Lune isn't installed on Claude's side.
- No concept images from before the build. Claude can't make pictures on this computer without a paid service, so the table above and the build scripts are the spec.
- The wireframes aren't here. The build script makes one for each part.

To rebuild one: `blender --background --factory-startup --python models/kit/build.py -- JunkScattergun <folder outside the repo>`
