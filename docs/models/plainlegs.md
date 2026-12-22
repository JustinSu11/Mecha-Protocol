# The twelve plain legs, in the approved look

Claude built these on 2026-12-22, after Justin said about the twelve quadruped legs that all the parts should follow that direction. IDs, names, sizes, styles and stats stay. The shapes come from [the approved legs](../references/mech-look/README.md), set upright: a black hip and knee, two pistons, one long blade over the shin with a free point above the knee, a cuff and a claw foot.

![The twelve legs, Junk at the top left to Forbidden at the bottom right](plainlegs.jpg)

These are test renders in Blender. The flames, threads, dust, shards and rings aren't in the models. The game draws them in code from the part's [set](../references/effects/sets.md), so they will look somewhat different there.

| Part | Colors | Set | Triangles | Meshes |
| --- | --- | --- | --- | --- |
| Crane Leg, `JunkLeg` | A scrapped crane: faded orange with a mint green panel from another machine | None | 14,804 | 11 |
| Jack Stand, `SalvageLeg` | Garage red worn to the metal, with a steel gray plate | None | 14,454 | 11 |
| Lift Leg, `StreetLeg` | A yellow and gray scissor lift | None | 13,804 | 11 |
| Stomper, `RiotLeg` | Riot police navy with a white band | None | 13,441 | 11 |
| Marching Leg, `MilitaryLeg` | Desert sand with a brown plate | None | 13,079 | 11 |
| Pile Driver, `SiegeLeg` | Foundry green with copper | None | 12,937 | 11 |
| Conqueror Leg, `WarlordLeg` | Oxblood lacquer over black, with gold blades | Elephant Guard | 14,050 | 12 |
| Titan Leg, `ColossusLeg` | Weathered bronze and slate over golden light | Titan | 14,068 | 12 |
| Quake Leg, `CataclysmLeg` | Dusty concrete split by ocher light | Earthquake | 13,934 | 12 |
| Tyrant Leg, `ExtinctionLeg` | Bleached bone and dark hide over honey amber | Fossil | 15,044 | 11 |
| Pilgrim of God, `GodLeg` | Ivory and rose gold over a soft mint light | Pilgrim | 14,728 | 11 |
| Worldstrider, `ForbiddenLeg` | Near-black violet and cyan over magenta light | Forbidden Knowledge | 14,400 | 11 |

Together 168,743 triangles. The width shows the style: Sprinters are thinner and Haulers thicker (Claude's choice). The colors are Claude's choice, too.

**Checked:** `lune run models` passes all twelve. Every leg stays in its block of 12 x 50 x 16 studs. All 135 meshes sort into the piece they were built for, at the cuts in `LegSkin.split`.

**Not done:** nobody has seen them in Studio yet.
