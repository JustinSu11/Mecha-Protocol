# The twelve mortars, as a Robocraft blend

Claude rebuilt these on 2026-12-22 with Claude Opus 5.6, in the look that Justin chose from [this comparison](part-remakes.jpg) on 2026-12-21 ("Looks good"). They replace the twelve that Claude made on 2026-12-20 and keep the part ID, size, style and stats. The themes are Claude's choice.

![The twelve before and the new twelve](mortars-old-new.jpg)

**What they share:** 16 wide, 20 high, 20 deep, with the pivot in the middle and the mount on the bottom. A black turntable and core with one light strip around it, two calm shells, and two cheeks with a clutch that hold the pipe. All of that comes from `models/kit/mortar.py`. The pipe leans 28° to the front and ends exactly where `src/shared/Barrel.luau` lets the shell out. Grades 1 to 3 have no light, so their strips are bare metal or paint. Nothing moves inside the model.

| Style | What shows it | Middle of the mouth (right, front, up) | Bore |
| --- | --- | --- | --- |
| Plain | One pipe between two cheeks | 0, 4.45, 7.55 | 5.2 |
| Siege | A huge bore, as wide as the cheeks allow | 0, 3.95, 6.6 | 8.0 |
| Quick fuse | A slim pipe with rings, and four finned shells behind it | 0, 5.25, 8 | 4.3 |
| Carpet | Three thin pipes side by side, 3.5 studs apart | 0 and ±3.5, 5.6, 8.55 | 2.7 each |

**Each one has a world of its own.** Every photo is CC BY. None of the references comes from our own build code.

| Part, with its sheet | Style | Theme | Reference | Glow | Triangles | Before |
| --- | --- | --- | --- | --- | --- | --- |
| [Stovepipe](mortars/JunkMortar.jpg), `JunkMortar` | Plain | A wood stove on a turntable, and its chimney in odd sheets is the barrel | [woodstove](https://www.flickr.com/photos/detroitkat/285745750) | None | 11,506 | 19,238 |
| [Trash Chute](mortars/SalvageMortar.jpg), `SalvageMortar` | Carpet | A dumpster with its lid thrown open, and three rubble chutes stick out of it | [anti-ohio dumpster](https://www.flickr.com/photos/75001512@N00/203328009) | None | 12,103 | 15,819 |
| [Fence Hopper](mortars/StreetMortar.jpg), `StreetMortar` | Quick fuse | The fire escape of an apartment block: a landing with a railing, and a ladder up the pipe | [Fire Escape](https://www.flickr.com/photos/-marlith-/2260767359) | None | 11,658 | 22,186 |
| [Checkpoint](mortars/RiotMortar.jpg), `RiotMortar` | Siege | A police truck that blocks the road: grille and push bar in front, a light bar at the back | [police truck 3/4 view](https://www.flickr.com/photos/figgenhoffer/2623881254) | Strip, light bar | 10,012 | 14,384 |
| [Howitzer](mortars/MilitaryMortar.jpg), `MilitaryMortar` | Siege | A railway howitzer: a riveted flat car, a huge bore, and a crane with the next shell | [Railway howitzer](https://www.flickr.com/photos/lac-bac/16776501022) | Strip, signal lamp | 12,234 | 17,560 |
| [Wall Hopper](mortars/SiegeMortar.jpg), `SiegeMortar` | Quick fuse | The corner of a sandstone fort with battlements, and a ladder with hooks up the pipe | [Battlements at Red Fort](https://www.flickr.com/photos/toasty/5635502226) | Strip, loopholes | 11,856 | 18,268 |
| [Tribute](mortars/WarlordMortar.jpg), `WarlordMortar` | Carpet | The crown jewels of everyone who lost: a chest of gold, a great cross, and a crown on each pipe | [Crown Jewels by Princess Michaela](https://www.flickr.com/photos/90412460@N00/7872875114) | Strip, some of the stones | 16,650 | 23,610 |
| [Skyfall](mortars/ColossusMortar.jpg), `ColossusMortar` | Plain | An observatory on a mountain top: the dome is slit open, and a barrel looks out | [Mount Hamilton- Lick Observatory](https://www.flickr.com/photos/the_tahoe_guy/3182849497) | Strip, slit, 4 windows | 10,470 | 14,472 |
| [Hailfire](mortars/CataclysmMortar.jpg), `CataclysmMortar` | Quick fuse | A car that the hail set on fire: dented panels, bare rims, and burning stones still stuck in it | [Burnt car 17 April 2011 Banias Syria](https://www.flickr.com/photos/syriana2011/5650225491) | Strip, hailstones, 1 headlight | 16,431 | 29,466 |
| [Sky Burial](mortars/ExtinctionMortar.jpg), `ExtinctionMortar` | Plain | The last big bird built its nest on a dead power pylon | [Eagles nest](https://www.flickr.com/photos/bhenry/7286343/) | Strip, eggs | 20,761 | 25,030 |
| [Hammer of Heaven](mortars/GodMortar.jpg), `GodMortar` | Siege | The forge where the gods work: an anvil in front, the fire below, the hammer cocked behind the bore | [Farrier Visit to CAM Forge](https://www.flickr.com/photos/travelista/6341817489) | Strip, horseshoe, fire, ring around the mouth | 10,350 | 18,314 |
| [Rain of Ruin](mortars/ForbiddenMortar.jpg), `ForbiddenMortar` | Carpet | Three black candles that should never be lit together, with wax run down over everything | [Burning Candles](https://www.flickr.com/photos/dudubatista/7405154672) | Strip, flames, rims, seal | 20,290 | 21,434 |

Together 164,321 triangles instead of 239,781.

**Counts and joints:**

- **Stovepipe:** 1 stove door with 3 slots, 1 chimney, 8 torn flaps on the rim, 1 kettle, 5 logs. The chimney hangs between the cheeks, and the stove stands in front of it.
- **Trash Chute:** 3 chutes of 4 buckets each, 2 fork pockets, 1 lid, 4 chains, 6 bags, 2 sprayed arrows. Chains tie the chutes together. They stand in the dumpster.
- **Fence Hopper:** 1 landing with 9 slats, 1 railing on 3 sides, 1 ladder with 10 rungs, 5 cooling rings, 4 shells. The landing sticks out of a brick wall. The ladder is bolted to the pipe.
- **Checkpoint:** 4 tires, 1 grille, 2 headlights, 1 push bar with 6 stripes, 1 light bar, 2 stars, 1 huge bore. The truck front, the push bar and the light bar bolt to the core.
- **Howitzer:** 2 girders with 9 rivets each, 4 rail wheels, 10 planks, 2 recoil cylinders, 1 crane, 1 shell, 1 lamp. The recoil cylinders sit on the back of the bore, and the crane stands on the deck.
- **Wall Hopper:** 2 round towers, 1 wall with 5 merlons and 4 loopholes, 8 merlons on the pipe, 1 ladder with 8 rungs, 4 shells. The wall and the towers stand on the core. The ladder hooks over the rim.
- **Tribute:** 3 pipes, 3 crowns of 6 points, 1 cross with 4 stones, 9 more stones on the base, 1 chest with 46 coins, 2 chains. The cross stands in front of the pipes, and the chest behind them.
- **Skyfall:** 1 dome of 18 plates, 8 ribs, 2 shutter rails, 12 windows, 1 barrel, 1 finder scope, 1 door with 3 steps. The dome stands on a round drum on the core. The barrel goes through the slit.
- **Hailfire:** 1 hood, 1 grille with 2 lamps, 4 wheels, 2 doors, 4 bent roof bars, 5 cooling rings, 6 hailstones, 2 shells in a rack, 2 big shells with their fins above the roof bars. The panels hang on the core, and the roof bars are bent around the pipe.
- **Sky Burial:** 4 pylon legs, 2 cross arms with 4 insulators, 130 branches, 5 eggs, 3 bone rings, 8 talons, 10 feathers. The nest lies between the pylon legs, around the barrel.
- **Hammer of Heaven:** 1 anvil, 1 horseshoe, 2 fire doors, 1 hammer, 16 leaves on the bore, 2 gold rings, 12 bricks. The anvil and the hammer stand on the deck, in front of the bore and behind it.
- **Rain of Ruin:** 3 candles, 24 drips on them, 3 silver cups, 2 arms, 7 burnt down candles, 6 drips on the front, 1 seal. The cups hold the candles. The wax lies on the deck and runs over its edge.

**Checked:** `lune run models` passes all twelve. Every piece touches the mortar with and without `Detail`. 37 rays for each pipe, from the mouth to 38 studs out, hit nothing. While it turns, no corner reaches further than 11.57 studs from the axis; before it was 12.06. Every label on the sheets points at a spot that a ray from the camera hits on that piece.

**Not done:** nobody has seen them in Studio or on a phone yet, and the drone between two mortars hasn't been tried with the new shapes.
