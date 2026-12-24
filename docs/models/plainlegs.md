# The twelve plain legs, each with its own design

**Rebuilt since 2026-12-24.** [The rebuilt guns and legs](rebuilt.md) shows which ones look different now.

Claude built these on 2026-12-22. Justin approved the shape of the plain leg and asked for many different designs, so the legs don't look copied and pasted. About these twelve Justin said yes, and that all the parts should follow this direction. IDs, names, sizes, styles and stats stay.

![The twelve legs, Junk at the top left to Forbidden at the bottom right](plainlegs.jpg)

[The same twelve in plain grey](../references/mech-look/twelve-designs-grey.jpg) show that the shape alone tells them apart. These are test renders in Blender. The flames, sparks, shards and rings aren't in the models. The game draws them in code from the part's [set](../references/effects/sets.md), so they will look somewhat different there.

What all twelve share: the joints of `LegSkin.SHAPES.Leg`, a black hip, knee and ankle, long shells and the finish of their grade. What differs: the thigh, the knee and the shin, and the foot comes from six kinds. Which one has what is in `DESIGNS` in `models/kit/walkleg.py`. Where the weight sits follows the style, and the idea to tell legs apart by that comes from [the legs of Armored Core VI](https://samurai-gamers.com/armored-core-6-fires-of-rubicon/bipedal-leg-units-list/).

| Part | Design | Colors | Set | Triangles |
| --- | --- | --- | --- | --- |
| Patchwork Leg, `JunkLeg` | A bent plate, a flared shin and two toes: the sample Justin approved first | A scrapped crane: faded orange with a mint green panel from another machine | None | 20,808 |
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

**Still to check in Studio:** the flames stayed behind a walking mech, and the God leg showed thin streaks instead of soft flames. [PR 832](https://github.com/JustinSu11/Mecha-Protocol/pull/832) changes both.

**Not tested:** a phone, and a match with 32 mechs.

## The second and third design in every rarity

Justin asked for several designs in each rarity on 2026-12-22. These 24 come next to the twelve above, with the same stats, joints and block. Justin approved them the same day. They are in the shared place since version 175 (backup 166).

![Design 2 and 3 of every rarity](plainlegs-2-3.jpg)

[The same 24 in plain grey](plainlegs-2-3-grey.jpg). Each has a shin that no other leg has. The three of one rarity have different thighs too, but some thighs come back in another rarity. `DESIGNS` in `models/kit/walkleg2.py` says which leg has what. The names, colors, designs and sets are Claude's choice. From Warlord up, each design belongs to another set than the first one.

| Part | Shin | Idea | Set | Triangles | Meshes |
| --- | --- | --- | --- | --- | --- |
| Downspout, `JunkLeg2` | Three short pipes with flanges, each one a little out of line | Bent gutter pipes in chalky teal, with rusted flanges | None | 20,999 | 15 |
| Odd Boot, `JunkLeg3` | One big patched plate on the outside, and nothing but the bone and a hose on the inside | One green car panel, and nothing on the other side | None | 18,655 | 14 |
| Leaf Spring, `SalvageLeg2` | A truck's leaf spring behind a plain front: five thin bows, each one shorter | A tow truck's navy paint and its own leaf springs | None | 15,744 | 14 |
| Toolbox Leg, `SalvageLeg3` | A slim front, and a big square case on the calf | A mechanic's orange with a steel case | None | 17,506 | 15 |
| Coilover, `StreetLeg2` | One big coil between two cups | Bus green and cream, on one huge spring | None | 22,090 | 14 |
| Fire Shutter, `StreetLeg3` | Flat steps all the way down, like a shutter, with the pistons showing between them | Shop shutter grey with a bright pink edge | None | 20,182 | 14 |
| Nightstick, `RiotLeg2` | A runner's blade: it goes back from the knee and swings forward to the ankle in one long bow | Matte black with a red stripe | None | 16,595 | 13 |
| Shield Wall, `RiotLeg3` | A tall curved shield that stands away from the leg on two brackets | Police white and navy | None | 16,292 | 15 |
| Puttee, `MilitaryLeg2` | Five short bands wrapped around the leg, each one over the next | Jungle green bands over drab brown | None | 19,882 | 15 |
| Field Splint, `MilitaryLeg3` | Four straight splints around the bone, held by three rings | Winter grey and white, with a red mark | None | 18,363 | 14 |
| Trebuchet, `SiegeLeg2` | A wedge in front, and a heavy block that hangs low behind it on two arms | Tarred timber brown and pig iron, with a brass weight | None | 16,591 | 14 |
| Double Barrel, `SiegeLeg3` | Two thick cylinders side by side in front, and a square brace behind them | Gun-blue steel with oxblood bands | None | 16,254 | 13 |
| Cutthroat, `WarlordLeg2` | A crescent that stands clear of the bone, from over the knee to the ankle | Midnight steel and black, with silver blades | Night Raid | 17,820 | 15 |
| Standard Bearer, `WarlordLeg3` | Long plates that stream back from the knee, one above the other | Crimson lacquer with bone-white streamers | Red Banner | 23,624 | 15 |
| Storm Pillar, `ColossusLeg2` | A six-sided pillar with a thick belt at both ends and one in the middle | Rain-dark slate and pewter, with copper belts | Thunderhead | 14,461 | 15 |
| Caldera, `ColossusLeg3` | A huge round guard over the knee and a round calf like a boulder, on a thin ankle | Scorched rock with ash, over running lava | Volcano | 14,811 | 15 |
| Breakwater, `CataclysmLeg2` | Three crests that roll back from the front edge, one behind the other | Harbor blue over wet concrete, with foam white | Hurricane | 18,129 | 15 |
| Fire Dancer, `CataclysmLeg3` | Long flames of metal that wind around the leg once | Burnt plum and copper plates that wind around a pink fire | Firestorm | 15,925 | 15 |
| Permafrost, `ExtinctionLeg2` | A cluster of tall crystals that grow up from the ankle | Blue-white ice plates over dark stone | Ice Age | 15,085 | 15 |
| Bare Bones, `ExtinctionLeg3` | A spine at the back, and pairs of ribs that close around the light in front | Old bone ribs around a green light | Reaper | 22,172 | 14 |
| Pillar of Law, `GodLeg2` | A temple's column: narrow staves with light between them, a wide head and a wide base | White marble staves with bright gold ends | Sunrise | 18,894 | 15 |
| Gatekeeper, `GodLeg3` | Two tall wings that rise from the ankle past the knee, like the halves of an open gate | Pearl and silver wings with blue light behind them | Heaven's Gate | 17,303 | 14 |
| Last Second, `ForbiddenLeg2` | Wide under the knee, almost nothing in the middle, and wide again at the ankle | Black glass with a blood red edge | Zero Hour | 16,483 | 15 |
| Collapsed Star, `ForbiddenLeg3` | A bright core between two broken shells that turn around it | Broken black shells around a violet core | Event Horizon | 27,875 | 15 |

Together 441,735 triangles in 348 meshes. `lune run models` passes all 24, every leg stays in its block and nothing is loose. Nobody has looked at them on a phone or next to 31 other mechs yet.
