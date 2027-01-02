# Part sets and their effects

Justin's words, 2026-12-22: "Parts that are part of the same set should have the same effects while different sets have different effects". Asked what a set is, they picked **named sets**, several in each rarity.

So each of the 180 parts of grades 7 to 12 belongs to one of 30 sets, five in each grade. Which part goes where, the names, the colors and the movement are Claude's choices. Every set had seven parts. On 2026-12-22 the body blocks, CPUs, beams, hinges, ball joints, arms and tails left, and on 2026-12-24 the cloaking parts joined six sets, one in each grade, rotors and wings joined and hover pads left, so a set has three to nine parts now, still with a way to move and a weapon among them (Claude's choice, too). Thunderhead's only way to move is its second design of a spider leg, Cumulus.

![Two God sets: a leg and a gun of each](two-god-sets.jpg)

This is a test render in Blender, not the game. The gun in it is a sample shape.

- **What a set shares:** the color of the glow in the seams, the aura and how it moves. The shapes stay those of [the approved look](../mech-look/README.md).
- **More designs, more parts:** the tables below list the first design of each part. [Second and third designs](../../design/parts.md#several-designs-in-each-grade) name their set in `src/shared/Designs.luau`. Two designs of one part are never in the same set.
- **Players can change the color** of the effects on their own parts since 2026-12-22, see [Painting](../../design/painting.md#painting). The movement stays, so it has to be enough to recognize a set.
- **What makes two sets different:** the color and the movement. A new color on the same flame isn't enough.
- **What the grade adds** stays as it was: a light aura for grades 7 to 9, and a full one with floating shards and a ring under the legs for grades 10 to 12.
- **Where the numbers are:** `src/shared/Sets.luau`. `src/shared/Auras.luau` fits them to each kind of part.
- **Ashfall's seams** glow in its ember orange (255, 130, 70), because its grey can't be seen between grey and bone plates.
- **Hits** of grades 10 to 12 follow the set as well (Claude's reading). That isn't built yet.

The idea of one vision for a whole line of weapons is how [Riot makes Valorant's skins](https://playvalorant.com/en-us/news/dev/the-craft-and-fantasy-of-valorant-weapon-skins).

## Warlord

| Set | The effect | Parts |
| --- | --- | --- |
| Elephant Guard | Molten orange flames and falling sparks | War Elephant, Conqueror Leg, Vulture's Bane, Tribute, Skullcracker, Warhorse |
| Blood Throne | Dark red fire that drips like hot wax | Decree, Ultimatum, Warcry, War Chariot |
| Red Banner | Pink-red flames that sway like torn cloth in the wind | Warband Crawler, Warlord's Welcome, Rabble Rouser, Warlord's Ward, War Spider, Battle Standard |
| Night Raid | Slow indigo flames and smoke with amber sparks blinking in it | Ambush, Silencer, Blitz Skate, Raider's Haul, Bounty Hunter, War Compass, Headhunter, Cloak and Dagger, Night Talon |
| Beastmaster | Green embers and black feathers of smoke | War Hawk, War Drum, Warlord's Fist, Lifeline, Warpath |

## Colossus

| Set | The effect | Parts |
| --- | --- | --- |
| Living Mountain | Teal crystal dust and slowly circling pebbles | Hanging Mountain, Spine of the Mountain, Heart of the Mountain, Mountain Heart, Mountain Cleaver, Canyon Leaper, Crag Walker, Stone Condor |
| Thunderhead | Blue fire that flickers in bursts, with lightning jumping through it | Thunderbird, Thunderstone, Thunderhead, Stormchaser, Cloudbreaker, Skyfall |
| Volcano | Lava drops, black smoke and heat | Volcano Vent, Eruptor, Groundbreaker, Millstone, Rockslide, Goliath Crawler, Keystone |
| Titan | Slow golden light and bronze sparks | Titan Leg, Titan Fist, Atlas Rotor |
| Glacier | Cold blue flames that barely rise, over white fog that sinks, with snow | Glacier Tread, Avalanche, Boulder Runner, Seven-League Boot, Long Shadow, Whiteout |

## Meltdown

| Set | The effect | Parts |
| --- | --- | --- |
| Faultline | Lava arcs spitting out of the seams | Tectonic Leg, Faultcutter, Fault Skater |
| Earthquake | Ocher fire in bursts, with dust and stones jumping off the ground | Quake Leg, Tremor Talon, Earthshaker, Landslide, Earthgrinder, Richter Stilt |
| Hurricane | Rain and wind whipping around in a circle | Stormline, Eye of the Storm, Stormwall, Shrapnel Storm, Hailfire, Rift Jumper, Cyclone Blades |
| Firestorm | Pink and yellow fire twisting like a tornado | Firestorm, Firebloom, Phoenix Thread, Solar Flare, Meteor Shower, Eruption, Ruin Roller, Fata Morgana |
| Doomsday | Sick yellow-green flames that twist, with gas and buzzing specks | Plague Crawler, Plague of Locusts, Doomsayer, Evil Eye, Meltdown Cannon, Last Siren |

## Extinction

| Set | The effect | Parts |
| --- | --- | --- |
| Ice Age | Pale ice-blue flames, slow and tall, and ice needles hanging still | Mammoth Leg, Dead Air, Last Rites, Still Point, Vanishing Point, Extinction March |
| Meteor | White-hot streaks and burning rocks | Meteor Plow, Falling Star, Comet Wheel, Impact Event, Dinosaur Killer |
| Fossil | Honey amber light with bone dust | Fossil Fuel, Tyrant Leg, Raptor Leg, Amber Shell, Bone Rain, Amber Gyre |
| Ashfall | Low flames of dying embers, with grey ash falling around them | Ashfall, Ash Rain, Sky Burial, Empty Sky, Last Light, Last Witness, Cinder Wing |
| Reaper | Tall ghost-green flames with a dark trail | Last Harvest, Carrion Swarm, Last Swarm, No Escape, Grave Strider, Hollow Shroud |

## God

| Set | The effect | Parts |
| --- | --- | --- |
| Heaven's Gate | Blue flame with gold sparks | Floating Temple, Judgment Bolt, Sanctuary, Pillar of Light |
| Seraph | White feathers of light that drift down | Seraph Crawler, Seraph's Arrow, Guardian Angel, Angel's Leap, Wings of Light, Glory Wing |
| Sunrise | Golden rays that swell and shrink | Chorus of Suns, Sun Disc, Hammer of Heaven, Lightkeeper, First Ray, Total Eclipse, Halo of Dawn |
| Final Judgment | White-gold lightning striking down | Divine Verdict, Judgment, Wrath, Smite, Thunderclap, Divine Balance, Winged Sandal |
| Pilgrim | Soft mint light and threads of incense | Pilgrim of God, Pilgrimage, Thousand Prayers, Aqua Vitae, Hush, Fathom |

## Calamity

| Set | The effect | Parts |
| --- | --- | --- |
| Event Horizon | Violet light pulled inward around pure black | Null Lance, Singularity Seed, Gravity's End, Light's End |
| Nightmare | Pale green ghost fire and black smoke | Fifth Horseman, Familiar, Lazarus, Endless Scream, Nightmare Crawler, Dead Center, Widowmaker |
| World's End | Charred red fire with a blue-white core | World-Breaker, Continent Splitter, Scorched Path, Rain of Ruin, Starburner, Icarus |
| Zero Hour | Crimson light that ticks out and flares again | Wheel of Endings, Fate, Zero Hour, Inevitable, Final Blow, Heat Death |
| Forbidden Knowledge | Magenta and cyan copies that glitch in and out | Reality Cutter, Elsewhere, Forbidden Speed, Untouchable, Worldstrider, Never Was, Impossible Angle |
