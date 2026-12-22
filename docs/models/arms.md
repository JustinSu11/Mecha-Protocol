# The 36 punching arms

Claude built these on 2026-12-22, three designs in each grade. They take the place of the twelve small fists. Justin liked the idea of arms that punch, so that someone can build a gorilla mech, and picked them over the small fists after seeing one arm in four rarities. **On hold since the same day:** he wants the arms designed from scratch together with their effects, so these are not uploaded and other models will replace them. The finish is [the approved look](../references/mech-look/README.md). The names of the first designs and all stats stay. The shapes, colors, sets and the new names are Claude's choice.

![All three designs of each grade](arms-three-designs.jpg)

**What makes them gorilla arms:** the forearm is the widest part, the fist is as wide as the forearm, and the hand hangs near the feet. Every forearm belongs to one design only. Shoulder guards and hands come back in other pairs. I found no ape mech in [Mech Revolution](https://www.roblox.com/games/110794672790515/Mech-Revolution), so the shape is our own in its style.

**How they are built:** `models/kit/punch.py` puts an upper arm, a forearm and a hand together, which turn at the shoulder, the elbow and the wrist. `src/shared/Punch.luau` has the same joints. The block is 24 studs wide, 76 high and 30 deep. Guards, horns and blades may stand out of it, up to 11 studs at the top and 13 at the back: only the block gets hit. Each arm has at most 15 meshes.

**Left and right:** a part can't be flipped in Roblox, so `build.py` also writes the mirror image, such as `JunkFistLeft.glb`. That makes 72 models. `src/shared/PartBlock.luau` picks the right one.

| Part | Style | Set | Design | Triangles |
| --- | --- | --- | --- | --- |
| Engine Block, `JunkFist` | Fist | None | A square chute of odd rusty panels with four pistons for fingers. | 14,846 |
| Oil Drum, `JunkFist2` | Fist | None | A dented blue drum with rolled rings and two fingers as wide as doors. | 12,906 |
| Back Hoe, `JunkFist3` | Fist | None | Bare pistons behind one long yellow slab, with three claws. | 14,983 |
| Cinder Block, `SalvageFist` | Hammer | None | Three grey blocks that get bigger, over a sledgehammer. | 11,017 |
| Boom Arm, `SalvageFist2` | Hammer | None | An open crane boom in red, with three claws. | 13,314 |
| Dig Site, `SalvageFist3` | Hammer | None | A digger's bucket that reaches down over the hand. | 12,031 |
| Knuckle Duster, `StreetFist` | Jab | None | Slim and midnight blue, behind a brass bar with four studs. | 13,392 |
| Side Pipes, `StreetFist2` | Jab | None | Flared like a wheel arch, with two exhaust pipes past the elbow. | 14,356 |
| Roller Door, `StreetFist3` | Jab | None | Five slats that lie over each other like a shutter. | 13,624 |
| Hard Hat, `RiotFist` | Long reach | None | A round cap over the elbow and one long visor, over a flat press plate. | 11,383 |
| Tall Order, `RiotFist2` | Long reach | None | A tall curved shield from the elbow to the knuckles. | 12,589 |
| Night Shift, `RiotFist3` | Long reach | None | A slim arm with a heavy bar beside it. | 12,403 |
| Battering Fist, `MilitaryFist` | Long reach | None | Two sleeves that slide into each other behind a flat steel ram. | 11,586 |
| Breakthrough, `MilitaryFist2` | Long reach | None | Slanted sides that meet in one sharp edge. | 12,910 |
| Double Beam, `MilitaryFist3` | Long reach | None | Two separate beams with daylight between them. | 12,623 |
| Demolition Ball, `SiegeFist` | Hammer | None | A short cone over a huge ball that shows only its fingertips. | 11,724 |
| Watchtower, `SiegeFist2` | Hammer | None | An eight-sided tower with battlements around the wrist. | 13,344 |
| Drop Forge, `SiegeFist3` | Hammer | None | Four thick columns between the plates of a press. | 12,028 |
| Warlord's Fist, `WarlordFist` | Jab | Beastmaster | Long scales with green light between them, and three raised blades. | 14,312 |
| Ivory Hook, `WarlordFist2` | Jab | Elephant Guard | Two long ivory tusks beside a broad fist. | 13,424 |
| Night Claw, `WarlordFist3` | Jab | Night Raid | Slim and dark, with three blades that sweep back. | 15,441 |
| Titan Fist, `ColossusFist` | Fist | Titan | A fluted bronze bracer, widest at the elbow. | 13,138 |
| Hot Rock, `ColossusFist2` | Fist | Volcano | Broken basalt around a burning core, open like a crater. | 12,428 |
| Ice Pick, `ColossusFist3` | Fist | Glacier | Long ice crystals that all lean down past the wrist. | 11,487 |
| Earthshaker, `CataclysmFist` | Hammer | Earthquake | Two huge halves with a glowing crack between them, over a sledgehammer. | 11,168 |
| Fire Whip, `CataclysmFist2` | Hammer | Firestorm | Rows of vents shaped like flames, blown back to the elbow. | 15,692 |
| Hurricane Hook, `CataclysmFist3` | Hammer | Hurricane | Three bands of armor that wind around the light. | 10,230 |
| Impact Event, `ExtinctionFist` | Long reach | Meteor | **New, approved by Justin on 2026-12-22:** iron fingers clenched around a meteorite, white-hot in front. The picture still shows the old one. | 58,908 |
| Rib Breaker, `ExtinctionFist2` | Long reach | Fossil | A spine with pairs of ribs that close around the light. | 29,494 |
| Harvest, `ExtinctionFist3` | Long reach | Reaper | Bone-thin, with one huge scythe that curves back over the elbow. | 15,148 |
| Smite, `GodFist` | Jab | Final Judgment | Ivory plates that hang free around a golden core. | 17,944 |
| Wing Beat, `GodFist2` | Jab | Heaven's Gate | Pearl plates and long feathers that fold back from the wrist. | 15,632 |
| High Noon, `GodFist3` | Jab | Sunrise | Two golden discs with rays around a bright rod. | 18,410 |
| Final Blow, `ForbiddenFist` | Fist | Zero Hour | Two black cones that meet in a thin bright waist. | 15,086 |
| Night Terror, `ForbiddenFist2` | Fist | Nightmare | Two long jaws with teeth, and the fist comes out of the mouth. | 18,680 |
| Gravity Well, `ForbiddenFist3` | Fist | Event Horizon | A thin arm inside a huge tilted ring. | 14,812 |
