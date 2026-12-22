# The twelve plain legs, each with its own design

Claude built these on 2026-12-22. Justin approved the shape of the plain leg and asked for many different designs, so the legs don't look copied and pasted. About these twelve Justin said yes, and that all the parts should follow this direction. IDs, names, sizes, styles and stats stay.

![The twelve legs, Junk at the top left to Forbidden at the bottom right](plainlegs.jpg)

[The same twelve in plain grey](../references/mech-look/twelve-designs-grey.jpg) show that the shape alone tells them apart. These are test renders in Blender. The flames, sparks, shards and rings aren't in the models. The game draws them in code from the part's [set](../references/effects/sets.md), so they will look somewhat different there.

What all twelve share: the joints of `LegSkin.SHAPES.Leg`, a black hip, knee and ankle, long shells and the finish of their grade. What differs: the thigh, the knee and the shin, and the foot comes from six kinds. Which one has what is in `DESIGNS` in `models/kit/walkleg.py`. Where the weight sits follows the style, and the idea to tell legs apart by that comes from [the legs of Armored Core VI](https://samurai-gamers.com/armored-core-6-fires-of-rubicon/bipedal-leg-units-list/).

| Part | Design | Colors | Set | Triangles |
| --- | --- | --- | --- | --- |
| Crane Leg, `JunkLeg` | A bent plate, a flared shin and two toes: the sample Justin approved first | A scrapped crane: faded orange with a mint green panel from another machine | None | 20,808 |
| Jack Stand, `SalvageLeg` | Square blocks on a bare screw jack, and a square pad | Garage red worn to the metal, with a steel gray plate | None | 18,397 |
| Lift Leg, `StreetLeg` | Three slats on the thigh, and two thin shells around a lifting cylinder | A yellow and gray scissor lift | None | 20,747 |
| Stomper, `RiotLeg` | Thin and sharp, with a blade in front of the knee, up on its toes | Riot police navy with a white band | None | 17,453 |
| Marching Leg, `MilitaryLeg` | A flared skirt, and one tall greave from the knee to the foot | Desert sand with a brown plate | None | 16,761 |
| Pile Driver, `SiegeLeg` | Two slabs around a cylinder, and a huge ram behind the shin | Foundry green with copper | None | 15,200 |
| Conqueror Leg, `WarlordLeg` | A round hip guard, a beak on the knee, blades swept back and claws | Oxblood lacquer over black, with gold blades | Elephant Guard | 19,520 |
| Titan Leg, `ColossusLeg` | A wall: round shells close over the thigh, and the shin is as wide | Weathered bronze and slate over golden light | Titan | 14,530 |
| Quake Leg, `CataclysmLeg` | One enormous block over the knee, and stacked hammers below it | Dusty concrete split by ocher light | Earthquake | 17,334 |
| Tyrant Leg, `ExtinctionLeg` | A heavy haunch, shields on the knee, and a calf with a spur | Bleached bone and dark hide over honey amber | Fossil | 17,697 |
| Pilgrim of God, `GodLeg` | Long smooth leaves, and a shin that widens like a robe | Ivory and rose gold over a soft mint light | Pilgrim | 18,163 |
| Worldstrider, `ForbiddenLeg` | Two thin blades with only the bone between them, and a split shin | Near-black violet and cyan over magenta light | Forbidden Knowledge | 18,249 |

Together 214,859 triangles, with 14 or 15 meshes each. The colors and the designs are Claude's choice.

**Checked:** `lune run models` passes all twelve. Every leg stays in its block of 12 x 50 x 16 studs, and no piece hangs loose. The name of each mesh says whether it belongs to the thigh, the shin or the foot, and the game cuts the leg by that.

**In the game:** in the shared place since version 159, 2026-12-22 (backup 156). In a local copy, mechs on the Junk, Siege, Warlord, Extinction, God and Forbidden legs stood and walked. The knees stay closed and the shapes and colors match the picture, at a steady 60 FPS with six mechs on Justin's PC.

**Still to fix:** while a mech walks, the flames stay behind it. The God leg shows thin streaks instead of soft flames.

**Not tested:** a phone, and a match with 32 mechs.
