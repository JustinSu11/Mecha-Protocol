# The twelve splash launchers, as a Robocraft blend

Claude rebuilt these on 2026-12-21 with Claude Opus 5.6, in the look that Justin chose from [this comparison](part-remakes.jpg) the same day ("Looks good"). They replace the twelve that Claude made on 2026-12-19 and keep the part ID, size, style and stats. The themes are Claude's choice.

![The twelve before and the new twelve](launchers-old-new.jpg)

**What they share:** 14 wide, 14 high, 28 deep, with the pivot in the middle and the muzzle at the front. A black core with one light strip and the mount from `models/kit/blend.py`. The barrel and the round shell that waits in it come from `models/kit/launcher.py`. The bearing is on the left and the clutch on the right, as before. Grades 1 to 3 have no light, so their strips are bare metal or paint. Nothing moves inside the model.

**The style still shows:** a Launcher has a fat tube, a Wide burst the widest mouth, and a Rapid a wheel of chambers or suns around its barrel. A Long tube reaches forward on a thinner barrel and has something to aim with: a scope, two periscopes, or the eyes of the trilobite.

**Each one has a world of its own.** Every photo is CC BY. None of the references comes from our own build code.

| Part, with its sheet | Style | Theme | Reference | Glow | Triangles | Before |
| --- | --- | --- | --- | --- | --- | --- |
| [Paint Can](launchers/JunkLauncher.jpg), `JunkLauncher` | Launcher | A paint can with its lid gone and paint over the rim, and a rack of cans behind | [Paint Cans in Shed](https://www.flickr.com/photos/tim_uk/7623683646) | None | 14,402 | 22,228 |
| [Popcorn Maker](launchers/SalvageLauncher.jpg), `SalvageLauncher` | Rapid | A washing machine whose drum is the revolving cylinder | [Washing Machine](https://www.flickr.com/photos/stradablog/14394943525) | None | 13,514 | 16,546 |
| [Party Popper](launchers/StreetLauncher.jpg), `StreetLauncher` | Wide burst | A gumball machine: a globe full of gumballs, a wide mouth and a coin knob | [Gumballs](https://www.flickr.com/photos/spcummings/2119205660) | None | 15,886 | 22,914 |
| [Tear Gasser](launchers/RiotLauncher.jpg), `RiotLauncher` | Long tube | A gas mask with two lit lenses, a ribbed hose and a filter can at the mouth | [Tear Gas Masks](https://www.flickr.com/photos/ramyraoof/6410781177) | Strip, lenses, rear light | 13,404 | 17,944 |
| [Grenadier](launchers/MilitaryLauncher.jpg), `MilitaryLauncher` | Long tube | A wartime submarine that fires from one big torpedo tube | [USS Diablo (SS-479) Submarine](https://www.flickr.com/photos/bantam10/18131930233/) | Strip, periscopes, slots | 10,880 | 23,272 |
| [Powder Keg](launchers/SiegeLauncher.jpg), `SiegeLauncher` | Wide burst | An oak wine barrel with iron hoops, and two powder kegs with a burning fuse | [Wine Barrels](https://www.flickr.com/photos/feserc/3072090527) | Strip, spark on the fuse | 14,182 | 22,954 |
| [Warlord's Welcome](launchers/WarlordLauncher.jpg), `WarlordLauncher` | Launcher | A knight's armor: the shot leaves through the open visor of the helmet | [One of many suits of armour](https://www.flickr.com/photos/candy-s/9902379945) | Strip, visor slits, breech | 14,172 | 20,102 |
| [Eruptor](launchers/ColossusLauncher.jpg), `ColossusLauncher` | Rapid | The drum of a concrete mixer, loaded with molten rock | [Cement Mixer](https://www.flickr.com/photos/manuuuuuu/5890890015) | Strip, chambers, hopper, rear light | 12,052 | 16,829 |
| [Firebloom](launchers/CataclysmLauncher.jpg), `CataclysmLauncher` | Wide burst | A burnt log, charred into blocks, that burst open like a flower | [Burned tree](https://www.flickr.com/photos/pruzicka/523644279) | Strip, cracks, petals, shell | 13,134 | 19,884 |
| [Ashfall](launchers/ExtinctionLauncher.jpg), `ExtinctionLauncher` | Long tube | A fossil trilobite lies along the tube and looks down it with two lit eyes | [Trilobites](https://www.flickr.com/photos/dalbera/14942564599) | Strip, eyes, rear light | 16,720 | 19,720 |
| [Chorus of Suns](launchers/GodLauncher.jpg), `GodLauncher` | Rapid | The rose window of a cathedral is the wheel, with six suns in its panes | [Rose Window, Basilica de Sagrada Familia](https://www.flickr.com/photos/karnad/8403100049) | Strip, suns, 2 windows, rear window | 15,186 | 26,472 |
| [Singularity Seed](launchers/ForbiddenLauncher.jpg), `ForbiddenLauncher` | Launcher | A bank vault that has to keep a black ball from getting out | [Antique bank vault](https://www.flickr.com/photos/citizenhelder/2043768402) | Strip, ring around the ball, slots | 17,972 | 23,684 |

Together 171,504 triangles instead of 252,549.

**Counts and joints:**

- **Paint Can:** 1 big can, 15 drips, 1 wire handle, 4 small cans in a rack, 1 round shell. The big can grips the front of the core. The rack stands on the tin box.
- **Popcorn Maker:** 1 case, 1 door ring, 1 drum with 5 chambers, 1 barrel, 3 knobs, 2 hoses. The case sits on the core. The hoses run from the pump box to it.
- **Party Popper:** 53 gumballs in 3 rows, 4 bands, 1 wide mouth, 2 coin knobs, 1 prize chute. The bands hold the globe between the collar and the mouth.
- **Tear Gasser:** 2 lenses, 1 hose with 5 ribs, 1 filter can at the front, 2 at the back, 4 straps, 1 sight. The mask is strapped to the core. The hose runs out of its mouth.
- **Grenadier:** 1 hull, 1 keel, 5 deck planks, 1 tower with 2 periscopes, 4 fins, 2 propellers, 1 door. The stern, the keel and the tube bolt to the core.
- **Powder Keg:** 18 staves, 3 hoops, 1 iron mouth, 2 kegs of 12 staves, 1 fuse. The big barrel grips the core. The kegs lie in an iron cradle.
- **Warlord's Welcome:** 1 visor with 6 slits, 1 chin guard, 4 rows of lapped plates, 2 shoulders of 3 plates, 1 plume of 7 feathers. The visor turns on two gold rivets. The plates are lapped over the core.
- **Eruptor:** 1 drum with 5 stripes and 5 chambers, 1 ring gear, 1 barrel, 1 hopper, 1 chute, 8 vents. The drum sits on the ring gear and two rollers in front of the engine block.
- **Firebloom:** 7 petals of raw wood, about 140 blocks of char, 3 branches, 4 rings on the stump, 1 shell. The petals grow out of the log. The char sits on a glowing core.
- **Ashfall:** 1 head shield, 2 eyes of 17 lenses, 9 body plates, 24 spines, 1 tail, 1 slab. The trilobite lies on the core. The slab closes the back.
- **Chorus of Suns:** 1 stone ring, 12 petals, 6 suns, 6 glass panes, 4 pointed windows, 4 spires, 2 buttresses. The ring sits on the core with the barrel in its middle.
- **Singularity Seed:** 1 door with 12 bolts, 3 small gears, 1 big gear, 1 dial, 1 handwheel with 5 spokes, 1 black ball, 3 clamps. The door closes the front of the core. The clamps hold the ball.

**Checked:** `lune run models` passes all twelve. Every piece touches the gun with and without `Detail`. Every label on the sheets points at a spot that a ray from the camera hits on that piece.

**Not done:** nobody has seen them in Studio or on a phone yet.
