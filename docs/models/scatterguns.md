# The twelve scatterguns, as a Robocraft blend

Claude rebuilt these on 2026-12-21 with Claude Opus 5.6. Justin chose the look from [this comparison](part-remakes.jpg) the same day ("Looks good"). They replace the twelve that Claude made on 2026-12-19 and keep the part ID, size, style and stats. The themes are Claude's choice.

![Today's twelve and the new twelve](scatterguns-old-new.jpg)

**What they share:** 12 wide, 10 high, 24 deep, with the pivot in the middle and the muzzle at the front. A black core with one light strip, two plain shells over it, and the mount from `models/kit/blend.py`. The bearing is on the left and the clutch on the right, as before. Grades 1 to 3 have no light, so their strip is bare metal. Nothing moves inside the model.

**Each one has a world of its own.** Every photo is CC BY. None of the references comes from our own build code.

| Part, with its sheet | Style | Theme | Reference | Glow | Triangles | Before |
| --- | --- | --- | --- | --- | --- | --- |
| [Bucket of Bolts](scatterguns/JunkScattergun.jpg), `JunkScattergun` | Plain | A rusted tank with hoops and brace rods, fed by a bin of loose bolts | [Rustbucket in afternoon sun](https://www.flickr.com/photos/danbri/62425217/) | None | 12,348 | 17,610 |
| [Hail Mary](scatterguns/SalvageScattergun.jpg), `SalvageScattergun` | Blunderbuss | A cracked church bell on its side, held by its old timber yoke | [The Liberty Bell](https://www.flickr.com/photos/sfslim/5414143156) | None | 10,858 | 15,348 |
| [Street Sweeper](scatterguns/StreetScattergun.jpg), `StreetScattergun` | Choke | A road sweeping truck: a nozzle, a water tank and a roller brush | [Elgin Street Sweeper on Hastings](https://www.flickr.com/photos/sillygwailo/190525205) | None | 10,686 | 14,850 |
| [Dispersal Order](scatterguns/RiotScattergun.jpg), `RiotScattergun` | Auto | A fire hydrant, with a hose reel as the drum under the barrel | [Old school fire hydrant](https://www.flickr.com/photos/joerobb/7170268898) | Strip, lamp | 13,004 | 17,230 |
| [Trench Broom](scatterguns/MilitaryScattergun.jpg), `MilitaryScattergun` | Choke | A trench: a slotted jacket in barbed wire, timber planks and sandbags | [Barbed wire](https://www.flickr.com/photos/andy1120willis/19360582776) | Strip, rear lamp | 13,055 | 13,422 |
| [Grapeshot](scatterguns/SiegeScattergun.jpg), `SiegeScattergun` | Plain | An old bronze fortress gun on an iron carriage | [John Paul Jones Park Cannon](https://www.flickr.com/photos/squirrel02/12958002364) | Strip, fuse | 14,378 | 21,138 |
| [Rabble Rouser](scatterguns/WarlordScattergun.jpg), `WarlordScattergun` | Auto | A war drum laced with rope, as the drum magazine under the mouth | [Taiko drumming!](https://www.flickr.com/photos/vickimoore/4246471128) | Strip, 3 marks on the rear skin | 14,514 | 21,352 |
| [Rockslide](scatterguns/ColossusScattergun.jpg), `ColossusScattergun` | Blunderbuss | The bucket of a giant dragline excavator, and the winch that hauls it | [Rebecca & Caitlin in Big Muskie's Bucket](https://www.flickr.com/photos/bontempscharly/7716921394) | Strip, inside the winch | 10,786 | 17,630 |
| [Shrapnel Storm](scatterguns/CataclysmScattergun.jpg), `CataclysmScattergun` | Auto | An early jet engine that burst and still runs | [Whittle engine in Leicester](https://www.flickr.com/photos/tim_uk/7943457388) | Strip, burst can, behind the bores | 10,350 | 19,336 |
| [Bone Rain](scatterguns/ExtinctionScattergun.jpg), `ExtinctionScattergun` | Plain | The skull and ribs of a hunter that died long ago | [Skull](https://www.flickr.com/photos/cliche/2546957266) | Core, eyes | 14,888 | 20,476 |
| [Thunderclap](scatterguns/GodScattergun.jpg), `GodScattergun` | Blunderbuss | Glass insulators of a power line, stacked into a bell | [Glass disc insulators in a 110 kv power line](https://www.flickr.com/photos/vesa_linja-aho/8641208904) | Core, behind the glass | 13,782 | 30,716 |
| [Zero Hour](scatterguns/ForbiddenScattergun.jpg), `ForbiddenScattergun` | Choke | The bare movement of a watch that stopped at twelve | [Cartier Grand Complication Skeleton pocket watch](https://www.flickr.com/photos/70857601@N00/8932679903) | Strip, hand, twelve, balance wheel, behind the bores | 13,700 | 17,118 |

Together 152,349 triangles instead of 226,226.

**Counts and joints:**

- **Bucket of Bolts:** 3 hoops, 16 brace rods, 17 loose bolts, 8 bores. The barrel sits over the core, the bin behind the mount.
- **Hail Mary:** 1 bell with 2 cracks, 1 clapper, 2 timbers, 2 iron straps, 8 bores. The bell sits over the core, the yoke is the breech.
- **Street Sweeper:** 16 rows of bristles, 2 arms, 1 water tank, 8 bores. The brush turns on two arms at the back.
- **Dispersal Order:** 1 reel with 6 turns of hose, 2 side caps, 8 bonnet bolts, 1 lamp, 8 bores. The reel hangs on two arms under the barrel.
- **Trench Broom:** 12 slats, 3 turns of wire with 15 barbs, 8 planks, 4 sandbags, 8 bores. The jacket sits over the barrel, the planks and bags behind the mount.
- **Grapeshot:** 3 rings, 2 loops, 6 cannonballs, 1 breech knob, 2 gussets, 8 bores. The balls lie on a rail on each side of the breech, and a bolted gusset carries each rail.
- **Rabble Rouser:** 1 big drum with 36 tacks, 1 small drum at the back, 2 horns, 8 bores. The big drum hangs under the barrel.
- **Rockslide:** 5 teeth, 1 broken. 1 arch. 1 winch with 8 turns of wire rope, 8 bores. The bucket is the mouth, the winch the breech.
- **Shrapnel Storm:** 6 cans, 1 burst. 9 fan blades: 1 gone, 1 snapped. 1 toothed collar, 1 feed pawl, 5 bores. The cans sit around the barrel as its drum. The collar joins them, and the pawl grips the collar.
- **Bone Rain:** 8 upper teeth, 6 lower teeth, 2 front teeth, 7 ribs, 4 vertebrae, 8 bores. The skull closes over the core, the ribs around its back.
- **Thunderclap:** 4 glass discs, 4 gold prongs, 1 ring in 3 pieces, 7 turns of copper, 8 bores. The prongs and the ring float.
- **Zero Hour:** 4 wheels that get smaller, 2 driving wheels, 12 hour marks, 2 hands, 8 bores. The dial faces back, to the player.

Shrapnel Storm shows five bores, because the approved sample did. The other eleven show all eight, one for each pellet.

**Checked:** `lune run models` passes all twelve. Every piece touches the gun with and without `Detail`, and only the prongs and the ring of Thunderclap float, on purpose. Every label on the sheets points at a spot that a ray from the camera hits on that piece.

**Not done:** nobody has seen them in Studio or on a phone yet.
