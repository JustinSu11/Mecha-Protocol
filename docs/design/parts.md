# Parts

### Passives

Some parts have a passive: a small effect that works on its own. For example, a cloaked blink drive turns the mech invisible for 2 seconds after one of its parts breaks off.

- **The same passive never stacks.** A mech with ten cloaked parts gets the effect once, at the strength of one, with one shared cooldown. Different passives work side by side.
- **A passive has to make sense for its part.** Armor protects, movement parts help the mech move, and weapons change how they hit.
- **A part has one passive at most,** and most parts have none.
- A passive works only while a part that has it is still attached.
- **A passive that only changes its own gun is on each copy of that gun,** together with its weakness, such as Direct hit and Splinters below. It gives the other guns nothing (Claude's choice).
- The builder and the store show what each passive does, and the builder says when a second copy adds nothing.
- The server decides when a passive triggers.

Built so far: Cloak, Brace, Anchor, Grip, Overpressure, Second wind, Spring, Dig in, Crush, Balance, Crumple zone, Ramjet, Spin-up, Shred, Overclock, Follow-through, Direct hit and Splinters. That is all of them. Ramjet counts while a mech moves faster than its own movement parts can carry it, because the server doesn't trust a client about its thrusters. Dig in counts the time since the mech last moved faster than 3 studs a second, and being pushed counts as moving. Overpressure counts the time since the mech fired any weapon, and only one shot gets the bonus, from a gun that has the passive. Second wind only brings a shield back if a part with it is still attached. Only one style of a type has its passive, as the roster below says.

### The part roster

Justin's words, 2026-12-18: "there should be different ones, like there are a bunch of movement types and each type should have a bunch of different models that provide something different like different passives or stat tradeoff".

**Every type comes in four styles.** A racing wheel is fast and weak, and a hauler wheel is slow, light and tough. The 12 parts of a type are no longer the same part getting stronger: each has its own model, its own grade and one of the four styles. Justin approved the roster on 2026-12-18 ("Sounds good"). The numbers, the styles and their names are Claude's choices, to tune in playtests. **All of it is in the code,** stats and passives. The models in four styles come next.

- **Every part has its own name.** Justin's words, 2026-12-18: "names change for each rarity, no parts should have the same name". So the three parts of a style have three names, and all parts are named differently, 439 so far. The check fails if two names match, even if only capitals or spaces differ. Style names such as Racer are labels, and more than one type can use them.
- **Higher grades always do their job better.** Justin learned on 2027-01-01 that many parts were weaker than ones of a lower grade, and said: "we cannot allow inconsistencies like this" and "Any inconsistencies in the game needs to be corrected". So the main number of a part grows by 5% of the Junk part with every grade, whatever its style: damage or repair a second, cut, collision damage, carry, thrust, shield, how far a blink or an EMP reaches, and how long a cloak lasts. A stabilizer leaves 25% of a spin in every grade. Styles trade range, speed, weight, health, timing and passives instead, so those can still be lower on a higher grade. This replaces the style trades of 2026-12-18 that changed a main number. Which number is the main one, and what each style trades now, is Claude's choice.
- **No style is simply worse.** Each beats the plain one at something. A weapon that fires faster deals the same damage over time in weaker hits, and the part is tougher. Four plain machine guns deal 320 damage a second, and four plain cannons 299 in much harder hits.
- **No style is simply better.** Whatever it gains, it pays for with something else. Parts of one type and grade have the same Power whatever their style. The plain style is the middle.
- **Every style comes in three grades:** one from grade 1 to 4, one from 5 to 8 and one from 9 to 12. So every style can be earned by playing, and none needs Robux. Every Junk-Grade part is the plain one a new player starts with or buys first.
- **Later updates fill the gaps,** such as a racing wheel in a grade that has none.
- **The table lists the first design of each part.** The [other designs](#several-designs-in-each-grade) have the same style and stats, apart from the passives of launchers, and `src/shared/Designs.luau` lists them.
- **Styles of one type have the same size and fit in the same place,** so swapping one never breaks a build. Weight and speed can differ.
- **You can see the style from across the arena.** The shape shows it, not only the stats. The three parts of one style share that idea, each in the look of its own grade.
- **The builder, the store and the inventory show the style,** what it gains and what it costs.

**Movement**

| Type | Style | Gains | Pays with | Shows it with | Parts |
| --- | --- | --- | --- | --- | --- |
| Legs | Walker | Nothing special | Nothing | Even proportions | Patchwork Leg (Junk), Marching Leg (Military), Pilgrim of God (God) |
| Legs | Sprinter | 25% faster | 30% less health | Thin shin, bent back, light foot | Stomper (Riot), Conqueror Leg (Warlord), Worldstrider (Calamity) |
| Legs | Hauler | 40% lighter, 35% more health | 20% slower | Thick thigh, double pistons, wide foot | Jack Stand (Salvage), Titan Leg (Colossus), Tyrant Leg (Extinction) |
| Legs | Springer | **Spring:** the jump key makes the mech jump about 24 studs, even without thrusters | 15% less health | Big coil or piston at the ankle | Lift Leg (Street), Pile Driver (Siege), Quake Leg (Meltdown) |
| Reverse-joint legs | Hopper | Nothing special | Nothing | Bare spring or piston behind the shin | Pogo Stick (Junk), Trench Hopper (Siege), Angel's Leap (God) |
| Reverse-joint legs | Leaper | Jumps 40% higher | 20% less health | Two long springs, light foot | Barricade Jumper (Riot), Canyon Leaper (Colossus), Gravity's End (Calamity) |
| Reverse-joint legs | Strider | 20% faster | 15% less health | Thin shin, narrow foot with two toes | Curb Hopper (Street), Recon Strider (Military), Raptor Leg (Extinction) |
| Reverse-joint legs | Packer | 40% lighter, 25% more health | 15% slower | Double piston at the knee, wide foot | Car Jack (Salvage), Raider's Haul (Warlord), Tremor Talon (Meltdown) |
| Quadruped legs | Stander | Nothing special | Nothing | Each of the twelve has [its own design](../models/quadlegs.md) | Sawhorse (Junk), Siege Tower (Siege), Fifth Horseman (Calamity) |
| Quadruped legs | Hauler | 40% lighter, 25% more health | 15% slower | The same | Scaffold Leg (Salvage), War Elephant (Warlord), Mammoth Leg (Extinction) |
| Quadruped legs | Floater | Hovers twice as long | 15% less health | The same | Fire Hydrant (Street), Hanging Mountain (Colossus), Floating Temple (God) |
| Quadruped legs | Bulwark | Pushed around 40% less instead of 20% | 15% slower | The same | Roadblock (Riot), Blast Wall (Military), Tectonic Leg (Meltdown) |
| Spider legs | Climber | **Grip:** no speed loss on steep heaps | Nothing | Each of the twelve has [its own design](../models/spiderlegs.md) | Rebar Crawler (Junk), Warband Crawler (Warlord), Seraph Crawler (God) |
| Spider legs | Skitterer | 20% faster | 25% less health | The same | Alley Crawler (Street), Recon Crawler (Military), Last Swarm (Extinction) |
| Spider legs | Carrier | 40% lighter, 30% more health | 15% slower | The same | Picket Crawler (Riot), Goliath Crawler (Colossus), Nightmare Crawler (Calamity) |
| Spider legs | Digger | **Dig in:** 10% less damage taken after standing still for 2 seconds | 10% slower | The same | Hull Crawler (Salvage), Trench Crawler (Siege), Plague Crawler (Meltdown) |
| Arched spider legs | Climber | **Grip:** no speed loss on steep heaps | Nothing | Each of the twelve has [its own design](../models/spiderlegs.md) | Coat Hanger (Junk), War Spider (Warlord), First Ray (God) |
| Arched spider legs | Skitterer | 20% faster | 25% less health | The same | Fast Lane (Street), Field Tripod (Military), Grave Strider (Extinction) |
| Arched spider legs | Carrier | 40% lighter, 30% more health | 15% slower | The same | Riot Hook (Riot), Crag Walker (Colossus), Light's End (Calamity) |
| Arched spider legs | Digger | **Dig in:** 10% less damage taken after standing still for 2 seconds | 10% slower | The same | Crowbar (Salvage), Siege Ladder (Siege), Richter Stilt (Meltdown) |
| Roller-skating legs | Skater | Nothing special | Nothing | Two plain wheels in a frame | Shopping Cart (Junk), Blitz Skate (Warlord), Winged Sandal (God) |
| Roller-skating legs | Racer | Skates 20% faster | 15% less health | One slim row of tall wheels, vents on the calf | Pursuit Skate (Riot), Rapid Response (Military), Forbidden Speed (Calamity) |
| Roller-skating legs | Hauler | 40% lighter, 25% more health | 15% slower | Wide deck on four fat wheels | Longboard (Street), Boulder Runner (Colossus), Fossil Fuel (Extinction) |
| Roller-skating legs | Carver | Drifts about half as much while skating | 15% less health | Edged wheels and a brake blade at the heel | Inline Skate (Salvage), Breach Runner (Siege), Fault Skater (Meltdown) |
| Wheels | Roller | Nothing special | Nothing | Plain tire and rim | Bald Tire (Junk), Convoy Wheel (Military), Sun Disc (God) |
| Wheels | Racer | 20% faster | 25% less health | Smooth, narrow, open rim | Racing Slick (Street), War Chariot (Warlord), Comet Wheel (Extinction) |
| Wheels | Hauler | 40% lighter, 40% more health | 20% slower | Double tire, heavy hub | Armored Wheel (Riot), Juggernaut Wheel (Siege), Ruin Roller (Meltdown) |
| Wheels | Off-roader | Keeps 80% of its speed on a steep slope instead of 40% | 10% slower | Deep tread, visible suspension | Patched Tire (Salvage), Millstone (Colossus), Wheel of Endings (Calamity) |
| Tracks | Anchor | **Anchor:** pushed around 30% less | Nothing | Wide plates with spikes | Dozer Tread (Junk), Tank Tread (Military), Pilgrimage (God) |
| Tracks | Runner | 30% faster | 30% less health | Open sides, big drive wheel | Tractor Tread (Salvage), Warpath (Warlord), Extinction March (Extinction) |
| Tracks | Fortress | 30% more health | 20% slower | Armored skirts over the wheels | Paver Tread (Street), Fortress Tread (Siege), Scorched Path (Calamity) |
| Tracks | Crusher | **Crush:** the mech's collisions deal 10% more damage | 15% less health | Toothed roller in front | Crowd Roller (Riot), Glacier Tread (Colossus), Earthgrinder (Meltdown) |
| Rotors | Rotor | Nothing special | Nothing | One ring of blades on a mast | Weed Whacker (Junk), Battle Standard (Warlord), Amber Gyre (Extinction) |
| Rotors | Racer | 20% faster | 30% less health | Swept, narrow blades | Box Fan (Salvage), Atlas Rotor (Colossus), Cyclone Blades (Meltdown) |
| Rotors | Lifter | 50% lighter, 20% more health | 20% slower | Two stacked rings of blades | Crowd Chopper (Riot), Sky Crane (Siege), Widowmaker (Calamity) |
| Rotors | Armored | 30% more health | 20% slower | A guard ring around the blades | Whirlybird (Street), Airlift (Military), Halo of Dawn (God) |
| Wings | Wing | Nothing special | Nothing | A plain straight wing | Car Door (Junk), Stone Condor (Colossus), Cinder Wing (Extinction) |
| Wings | Swift | 20% faster | 30% less health | A thin wing swept back | Riot Kite (Riot), Strike Wing (Military), Glory Wing (God) |
| Wings | Lifter | 50% lighter, 30% more health | 20% slower | A double deck | Cardboard Glider (Street), Siege Glider (Siege), Last Siren (Meltdown) |
| Wings | Sturdy | 50% more health | 20% slower | A thick, armored leading edge | Ironing Board (Salvage), Night Talon (Warlord), Impossible Angle (Calamity) |

**Weapons**

| Type | Style | Gains | Pays with | Shows it with | Parts |
| --- | --- | --- | --- | --- | --- |
| Cannons | Cannon | Nothing special | Nothing | Barrel, body, mount | Scrapshot (Junk), Groundbreaker (Colossus), Meltdown Cannon (Meltdown) |
| Cannons | Longshot | 40% more range. **Overpressure:** the first shot after 5 seconds without firing deals 15% more damage | 25% less health | Very long barrel, sight on top | Riot Act (Riot), Longbow (Military), Dinosaur Killer (Extinction) |
| Cannons | Quickloader | Reloads 40% faster, 20% more health | Each hit is 40% weaker | Short barrel, drum or magazine | Second Shot (Salvage), Warcry (Warlord), Wrath (God) |
| Cannons | Charger | 30% more range, 30% more health | Charges for 0.9 seconds before each shot, where everyone sees it. It fires as often as a plain cannon | Coils or open segments around the barrel | Block Party (Street), Wallbreaker (Siege), World-Breaker (Calamity) |
| Machine guns | Gunner | Nothing special | Nothing | One barrel, belt feed | Rivet Gun (Junk), Thunderhead (Colossus), Firestorm (Meltdown) |
| Machine guns | Long barrel | 40% more range | 25% less health | Long cooled barrel, sight | Crowd Control (Riot), Field Gun (Military), Ash Rain (Extinction) |
| Machine guns | Rotary | **Spin-up:** fires up to 25% faster after 2 seconds on the trigger | Starts 20% slower | Several barrels that turn faster as it spins up | Rush Hour (Street), Hailstorm (Siege), Endless Scream (Calamity) |
| Machine guns | Slugger | Each shot deals 3 times the damage | Fires at a third of the rate, 20% less range | Thick short barrel, big shells | Nail Gun (Salvage), War Drum (Warlord), Thousand Prayers (God) |
| Railguns | Railgun | Nothing special | Nothing | Two long rails with a gap between them | Rebar Rifle (Junk), Decree (Warlord), Null Lance (Calamity) |
| Railguns | Heavy rail | 40% more damage | Reloads 40% slower | Thick rails, big capacitor block at the back | Girder Gun (Salvage), Spine of the Mountain (Colossus), Last Light (Extinction) |
| Railguns | Repeater | Reloads 40% faster, 20% more health | Each hit is 40% weaker | Short rails, a row of capacitors along the side | Lamp Post (Street), Overwatch (Military), Judgment Bolt (God) |
| Railguns | Long rail | 30% more range | 25% less health | Very long thin rails, scope on top | Curfew (Riot), Horizon Breach (Siege), Stormline (Meltdown) |
| Scatterguns | Scattergun | Nothing special | Nothing | Wide short barrel | Bucket of Bolts (Junk), Grapeshot (Siege), Bone Rain (Extinction) |
| Scatterguns | Choke | Half the spread, 30% more range | 30% less health | Barrel narrows toward the muzzle | Street Sweeper (Street), Trench Broom (Military), Zero Hour (Calamity) |
| Scatterguns | Auto | Reloads 40% faster, 20% more health | Each hit is 40% weaker | Drum magazine under the barrel | Dispersal Order (Riot), Rabble Rouser (Warlord), Shrapnel Storm (Meltdown) |
| Scatterguns | Blunderbuss | 40% more damage, 30% more health | Reloads 40% slower, 30% less range | Flared bell muzzle | Hail Mary (Salvage), Rockslide (Colossus), Thunderclap (God) |
| Splash launchers | Launcher | Nothing special | Nothing | Fat tube, round shells in a rack | Paint Can (Junk), Warlord's Welcome (Warlord), Singularity Seed (Calamity) |
| Splash launchers | Wide burst | The burst reaches 66 studs instead of 44 | 25% less range, 20% less health | Very wide muzzle, bulging shells | Party Popper (Street), Powder Keg (Siege), Firebloom (Meltdown) |
| Splash launchers | Rapid | Reloads 40% faster, 20% more health | Each hit is 40% weaker | Revolving cylinder | Popcorn Maker (Salvage), Eruptor (Colossus), Chorus of Suns (God) |
| Splash launchers | Long tube | 40% more range | 25% less health | Long tube with a sight | Tear Gasser (Riot), Grenadier (Military), Ashfall (Extinction) |
| Mortars | Mortar | Nothing special | Nothing | Short tube that points up, base plate | Stovepipe (Junk), Skyfall (Colossus), Sky Burial (Extinction) |
| Mortars | Siege mortar | 40% more damage | Reloads 40% slower | Huge bore, heavy base | Checkpoint (Riot), Howitzer (Military), Hammer of Heaven (God) |
| Mortars | Quick fuse | Lands after 1.2 seconds instead of 2 | 25% less range | Slim tube, fins on the shells | Fence Hopper (Street), Wall Hopper (Siege), Hailfire (Meltdown) |
| Mortars | Carpet | The burst reaches 120 studs instead of 80 | 25% less range, 20% less health | Several tubes side by side | Trash Chute (Salvage), Tribute (Warlord), Rain of Ruin (Calamity) |
| Flak | Flak | Nothing special | Nothing | Twin barrels that point up, shell rack | Bottle Rocket (Junk), Cloudbreaker (Colossus), Lightkeeper (God) |
| Flak | Airburst | The burst reaches 128 studs instead of 85 | 25% less range, 20% less health | Fat shells, wide muzzle brake | Fireworks Stand (Salvage), Vulture's Bane (Warlord), Icarus (Calamity) |
| Flak | Pom-pom | Reloads 35% faster, 20% more health | Each hit is 35% weaker | Four short barrels | Flare Gun (Riot), Arrow Storm (Siege), Meteor Shower (Meltdown) |
| Flak | High angle | 30% more range | 25% less health | Long thin barrels, ring sight | Pigeon Chaser (Street), Skywatch (Military), Empty Sky (Extinction) |
| Missiles | Missile | Nothing special | Nothing | Box of launch tubes | Roman Candle (Junk), Ballista (Siege), Inevitable (Calamity) |
| Missiles | Wide lock | Turns onto a mech up to 20 degrees off the aim instead of 12 | 20% less range | Wide sensor dish on top | Kettle (Riot), Bloodhound (Military), No Escape (Extinction) |
| Missiles | Fast lock | Locks in 1.3 seconds instead of 2.5 | 25% less health | Small tubes, a row of sensor eyes | Jumper Cable (Salvage), Stormchaser (Colossus), Seraph's Arrow (God) |
| Missiles | Warhead | 30% more damage | Reloads 30% slower | Two big tubes instead of many | Wrong Turn (Street), Ultimatum (Warlord), Doomsayer (Meltdown) |
| Seekers | Seeker | Nothing special | Nothing | Small gun with one sensor eye beside the barrel | Mosquito (Junk), Bounty Hunter (Warlord), Fate (Calamity) |
| Seekers | Wide eye | Turns onto a mech up to 14 degrees off the aim instead of 8 | 20% less range | Big round lens | Nosy Neighbor (Street), Falconer (Siege), Plague of Locusts (Meltdown) |
| Seekers | Swarm | Fires twice as often, 20% more health | Each hit is 50% weaker | Honeycomb of small muzzles | Hornet Nest (Riot), Wolfpack (Military), Carrion Swarm (Extinction) |
| Seekers | Long leash | 40% more range | 25% less health | Long barrel, antenna | Stray Dog (Salvage), Long Shadow (Colossus), Fathom (God) |
| Drones | Drone | Nothing special | Nothing | Small gun pod under one rotor | Toy Chopper (Junk), War Hawk (Warlord), Familiar (Calamity) |
| Drones | Gunship | 35% more damage, 30% more health | Reloads 35% slower, 20% less range | Two barrels, stub wings | Ceiling Fan (Salvage), Thunderbird (Colossus), Guardian Angel (God) |
| Drones | Lookout | 40% more range | 30% less health | Long barrel under a big lens | Pigeon (Street), Kestrel (Siege), Evil Eye (Meltdown) |
| Drones | Buzzer | Fires twice as often, 20% more health | Each hit is 50% weaker | Ring of small muzzles around the hull | News Chopper (Riot), Wingman (Military), Last Witness (Extinction) |
| Repair beams | Repair beam | Nothing special | Nothing | Emitter with a coil and a nozzle, no barrel | Duct Tape (Junk), Heart of the Mountain (Colossus), Last Rites (Extinction) |
| Repair beams | Long beam | 50% more range | 30% less health | Long focusing rod | Extension Cord (Salvage), Lifeline (Warlord), Phoenix Thread (Meltdown) |
| Repair beams | Surge | 50% more health | 30% less range | Thick coil, wide nozzle | Body Shop (Street), Blacksmith (Siege), Lazarus (Calamity) |
| Repair beams | Pulse | 20% more range | In one pulse a second, so it misses a squadmate who moves out of the aim | Round tank that fills and empties | First Responder (Riot), Field Medic (Military), Aqua Vitae (God) |
| Blades | Blade | Nothing special | Nothing | One clean edge | Sawmill (Junk), Headhunter (Warlord), Reality Cutter (Calamity) |
| Blades | Cleaver | 40% more health | 60% heavier | Broad, thick back | Chop Shop (Street), Mountain Cleaver (Colossus), Divine Verdict (God) |
| Blades | Razor | 40% lighter | 20% less health | Thin, with cutouts | Crowd Cutter (Riot), Bayonet (Military), Last Harvest (Extinction) |
| Blades | Shredder | **Shred:** a part it hits takes 10% more damage from everything for 3 seconds | 20% less health | Teeth or a saw chain | Table Saw (Salvage), Gate Cutter (Siege), Faultcutter (Meltdown) |
| Fists | Fist | Nothing special | Nothing | An arm with a broad fist | Engine Block (Junk), Titan Fist (Colossus), Final Blow (Calamity) |
| Fists | Hammer | 80% more damage | Punches every 1.8 seconds instead of every second | Huge striking face | Cinder Block (Salvage), Demolition Ball (Siege), Earthshaker (Meltdown) |
| Fists | Jab | Punches every 0.6 seconds, 20% more health | Each hit is 40% weaker | Slim, with a fast piston | Knuckle Duster (Street), Warlord's Fist (Warlord), Smite (God) |
| Fists | Long reach | Reaches 100 studs instead of 70 | 30% less health | The hand slides out on a rod | Hard Hat (Riot), Battering Fist (Military), Impact Event (Extinction) |

**Structure**

The body blocks are listed once, as medium. The other kinds have the numbers in [the table of blocks](builder.md#builder-and-validity-rules).

| Type | Style | Gains | Pays with | Shows it with | Parts |
| --- | --- | --- | --- | --- | --- |
| Cubes | Cube | Nothing special | Nothing | Small plain block | Medium Cube (Junk) |
| Slopes | Slope | Nothing special | Nothing | A cube cut on the slant from its back to its front | Medium Slope (Junk) |
| Corners | Corner | Nothing special | Nothing | A cube cut down to one tall edge at its back right | Medium Corner (Junk) |
| Inner corners | Inner corner | Nothing special | Nothing | A slope that also rises to its right | Medium Inner Corner (Junk) |
| Pyramids | Pyramid | Nothing special | Nothing | Rises from every side to a point | Medium Pyramid (Junk) |
| Points | Point | Nothing special | Nothing | A cube cut from its back right edge down to the two corners beside it | Medium Point (Junk) |
| Cut corners | Cut corner | Nothing special | Nothing | A cube with its front left top corner cut off | Medium Cut Corner (Junk) |
| Round slopes | Round slope | Nothing special | Nothing | A slope that bulges out in a quarter circle | Medium Round Slope (Junk) |
| Round corners | Round corner | Nothing special | Nothing | An eighth of a ball | Medium Round Corner (Junk) |
| Round inner corners | Round inner corner | Nothing special | Nothing | A cut corner that bulges out | Medium Round Inner Corner (Junk) |
| Hollow slopes | Hollow slope | Nothing special | Nothing | A slope that curves in | Medium Hollow Slope (Junk) |
| Hollow corners | Hollow corner | Nothing special | Nothing | A point that curves in | Medium Hollow Corner (Junk) |
| Hollow inner corners | Hollow inner corner | Nothing special | Nothing | A cut corner that curves in | Medium Hollow Inner Corner (Junk) |
| Cones | Cone | Nothing special | Nothing | A quarter of a cone, with its tip at the back right | Medium Cone (Junk) |
| Short rods | Short rod | Nothing special | Nothing | A thin bar, 2 cells long | Scrap Short Rod (Junk) |
| Rods | Rod | Nothing special | Nothing | A thin bar, 3 cells long | Scrap Rod (Junk) |
| Long rods | Long rod | Nothing special | Nothing | A thin bar, 5 cells long | Scrap Long Rod (Junk) |
| Rod elbows | Rod elbow | Nothing special | Nothing | A bar that bends from its bottom to its back | Scrap Rod Elbow (Junk) |
| Rod hubs | Rod hub | Nothing special | Nothing | A joint with an arm to every side | Scrap Rod Hub (Junk) |
| Frames | Frame | Nothing special | Nothing | Plain machine block, two cells each way | Big Cube (Junk) |

**Utility**

| Type | Style | Gains | Pays with | Shows it with | Parts |
| --- | --- | --- | --- | --- | --- |
| Ram plates | Plow | Nothing special | Nothing | Plain wedge | Snowplow (Junk), Avalanche (Colossus), Judgment (God) |
| Ram plates | Spiked | 40% lighter | 25% less health | Spikes or teeth | Crowd Breaker (Riot), Skullcracker (Warlord), Meteor Plow (Extinction) |
| Ram plates | Crumple | **Crumple zone:** 10% less collision damage taken | 40% heavier | Deep solid wedge | Road Grader (Street), Gate Crusher (Siege), Landslide (Meltdown) |
| Ram plates | Braced | **Brace:** 20% less collision damage taken while charging forward | 15% less health | Big shock absorbers behind it | Bull Bar (Salvage), Mine Plow (Military), Continent Splitter (Calamity) |
| Blinks | Blink | Nothing special | Nothing | Ring of coils around an empty middle | Fuse Box (Junk), Ambush (Warlord), Vanishing Point (Extinction) |
| Blinks | Sturdy | 50% more health | 40% heavier | Tall stack of coils | Slingshot (Salvage), Seven-League Boot (Colossus), Rift Jumper (Meltdown) |
| Blinks | Quick charge | Works again 30% sooner | 30% less health | Small coil, big cooling fins | Shortcut (Street), Quickstep (Military), Elsewhere (Calamity) |
| Blinks | Cloaked | **Cloak:** invisible for 2 seconds after a part breaks off, at most once every 20 seconds | 50% heavier | Coils inside a thick cage | Breach Step (Riot), Sally Port (Siege), Pillar of Light (God) |
| EMPs | EMP | Nothing special | Nothing | Dome with a spike on top | Car Battery (Junk), Thunderstone (Colossus), Hush (God) |
| EMPs | Light | 40% lighter | 20% less health | Wide flat dish | Blackout (Street), Jammer (Military), Dead Air (Extinction) |
| EMPs | Long jam | Jams for 40% longer | Takes 30% longer to work again | Tall coil tower | Fridge Magnet (Salvage), Silencer (Warlord), Heat Death (Calamity) |
| EMPs | Fast cycle | Works again 20% sooner | 25% less health | Small dome, capacitors around it | Stun Baton (Riot), Bell Ringer (Siege), Solar Flare (Meltdown) |
| Cloaks | Cloak | Nothing special | Nothing | A folded shroud over a round projector | Shower Curtain (Junk), Fog of War (Siege), Never Was (Calamity) |
| Cloaks | Sturdy | 50% more health | 40% heavier | Tall rolls of fabric | Dust Sheet (Salvage), Whiteout (Colossus), Hollow Shroud (Extinction) |
| Cloaks | Quick cloak | Works again 40% sooner | 35% less health | Small projector, cooling fins | Tinted Glass (Street), Cloak and Dagger (Warlord), Fata Morgana (Meltdown) |
| Cloaks | Deep cloak | Shimmers only within half the distance | 50% heavier | Projector inside closed shutters | Smoke Screen (Riot), Camo Net (Military), Total Eclipse (God) |
| Thrusters | Thruster | Nothing special | Nothing | One nozzle | Water Heater (Junk), Warhorse (Warlord), Starburner (Calamity) |
| Thrusters | Burner | 40% lighter | 30% less health | Wide nozzle, open fuel lines | Nitro Bottle (Street), Afterburner (Military), Eruption (Meltdown) |
| Thrusters | Rocket fist | **Follow-through:** all punches deal 10% more damage | 20% less health | Slim, no casing | Welding Tank (Salvage), Volcano Vent (Colossus), Wings of Light (God) |
| Thrusters | Ramjet | **Ramjet:** collisions deal 10% more damage while its thrusters make the mech faster than its movement parts | 20% less health | Intake in front, long body | Sprint Burner (Riot), Siege Rocket (Siege), Falling Star (Extinction) |
| Hover stabilizers | Stabilizer | Leaves 25% of a spin | Nothing | One spinning drum | Washing Drum (Junk), Counterweight (Siege), Divine Balance (God) |
| Hover stabilizers | Sturdy | 50% more health | 60% heavier | Two heavy rings | Disc Brake (Street), Gyroscope (Military), Still Point (Extinction) |
| Hover stabilizers | Overclocked | **Overclock:** all weapons reload 5% faster | 20% less health | Thin open ring | Steady Hand (Riot), War Compass (Warlord), Dead Center (Calamity) |
| Hover stabilizers | Balanced | **Balance:** the mech turns 10% faster | 15% less health | Ring that hangs loose in its frame | Flywheel (Salvage), Keystone (Colossus), Eye of the Storm (Meltdown) |
| Shields | Shield | Nothing special | Nothing | Emitter on a base | Microwave (Junk), Mountain Heart (Colossus), Sanctuary (God) |
| Shields | Big | 30% more health | 60% heavier | Large dish | Riot Screen (Riot), Rampart (Siege), Stormwall (Meltdown) |
| Shields | Light | 40% lighter | 20% less health | Small open emitter | Satellite Dish (Salvage), Radar Dome (Military), Untouchable (Calamity) |
| Shields | Second wind | **Second wind:** a broken shield comes back once per match at 25% strength, 10 seconds after it broke, even under fire | 15% less health | Two emitters, one folded away | Subwoofer (Street), Warlord's Ward (Warlord), Amber Shell (Extinction) |

### Part grades

| # | Grade | Finish | Effects |
| --- | --- | --- | --- |
| 1 | Junk-Grade | Rust, pipes, car parts, bolted plates | None |
| 2 | Salvage-Grade | Same family, better kept | None |
| 3 | Street-Grade | Same family, properly built | None |
| 4 | Riot-Grade | Clean steel and thick armor | None |
| 5 | Military-Grade | Clean steel, real weapon shapes | None |
| 6 | Siege-Grade | Heavy steel, oversized shapes | None |
| 7 | Warlord-Grade | Bold shapes and moving pieces | One living detail |
| 8 | Colossus-Grade | Huge shapes, exposed cores | A whole piece taken over by the theme |
| 9 | Meltdown-Grade | Exposed cores, barely contained | Loose pieces that move around the part |
| 10 | Extinction-Grade | Shapes that don't look human-made | Its own armor floats on a core, its own hit effects |
| 11 | God-Grade | Shapes that don't look human-made, floating pieces | Light and floating pieces change its outline, its own hit effects |
| 12 | Calamity-Grade | Looks like it could end the world | A small world of its own, its own hit effects |

**Grade 12 is called Calamity and grade 9 Meltdown since 2026-12-25.** Before, they were Forbidden and Cataclysm. Justin wanted a new name for the highest grade and picked Calamity. Cataclysm means nearly the same, so grade 9 got a new name with it (Claude's suggestion). Only what players read changed, in `Grades.shown`. Part IDs such as `ForbiddenCannon`, the models and older pages keep the old words, because saves use the IDs.

The effects of grades 7 to 12 are the goal for [new parts from scratch](#new-parts-from-scratch). Parts from before keep their aura until they are replaced.

- **Grades 1 to 6 look like their grade's name. Themes and effects start at grade 7.** Justin's words, 2026-12-23 UTC: "I think you've misunderstood the documentation or something. Tiers 1 through 6 on here have effects and themes but that does not fit tiers 1 through 6. Tiers 1 through 6 parts should reflect the name of their tier and then tier 7 and up thats where our cool designs and effects come in". Beyond that quote, this is Claude's reading:
  - **1 to 6:** you can name the grade just from looking at the part. All parts of a grade share its materials, colors and wear, and none has a theme of its own, such as a water heater or a leaf blower. They still have rich mechanical detail, and each type and design keeps its own shape.
  - **Effects:** none that decorate, so no aura, glowing core or floating pieces. What a part does when it works stays, such as a thruster's flame or a muzzle flash.
  - **7 to 12:** each part has its own theme and effects, as described below.
- **Mechs look like the ones in Mech Revolution, and grade shows in wear, light and auras.** Justin asked for this on 2026-12-22 and said of [this row](../references/mech-look/rarity-row.jpg) that it is exactly what they want. It replaces the Robocraft blend of 2026-12-21. Players still build every mech from parts: there are no prebuilt mechs. What that means is on [the page about the look](../references/mech-look/README.md).
- **Every type of part gets twelve different designs.** Justin asked for this on 2026-12-22, so parts don't look copied and pasted, and said after seeing [the twelve plain legs](../models/plainlegs.md) that all the parts should follow that direction. The twelve share the joints and the finish, and each has its own main shapes, so you can tell them apart in plain grey.
- **From grade 7 up, every part has its own theme, and grade only sets its finish.** Until 2026-12-23 this rule covered all grades. Grades 1 to 6 now follow the rule above. Justin's words, 2026-12-20: the models "follow a same theme as the other parts in the same rarity which is not the intent. Think like Valorant's and other games' rarities and how all their items look unique". So each part comes from a world of its own, such as a mining rig, a war shrine or an icebreaker's hull, with its own materials and palette. Grade decides how much finish it gets: wear, detail, lights, glow, moving and floating pieces, aura. The Finish column above is that dial, never a look that a grade's parts share. No two parts of one grade from 7 up share a theme. This is for the next round of model tuning; models that exist stay until then. The examples and the reference games are on [this page](https://claude.ai/artifact/R5N39cxja5Di7bHz55XDpT): Valorant ties features to the tier and themes to the collection, and Destiny 2 Exotics each look distinct. The example themes are Claude's. Justin confirmed it on 2026-12-20 with [this comparison](../references/themes/colossus-compare.jpg) of three Colossus models today against the same parts with their own themes ("Yes it does"). Those parts also have their own starting colors, so a grade's colors in `models/kit/grades.py` are no longer one set for every part of it. That last point is Claude's reading of the picture he approved.
- **One grade per part.** A part never comes in a second grade. A Junk cannon and a God cannon are different cannons with their own names, models and stats. No part is a recolor of another.
- **Higher grades look cooler.** Low grades look like everyday mech parts. Lights, effects and auras get more impressive with each step up.
- **A part's job is clear at a glance, at every grade.** A cannon always has a barrel, a body and a mount. A Junk cannon is a real cannon pieced together from scrap, not a pipe.
- **Higher grades are stronger and worth a little more Power.** Power rises by about 5% of the Junk value per grade, and strength rises to match. If a Junk cannon is 100, a Military one is about 120 and a Calamity one about 160. Strength means health, damage, push and how much a movement part carries. A higher grade doesn't change size, weight or speed. Weight and speed depend on the part's [style](#the-part-roster).
- **Every kind of part has all 12 grades at launch.** A kind is a job, such as cannon, blade or leg. Each kind starts with 12 parts, one for each grade, in four [styles](#the-part-roster). More designs of each follow.
- **The game grows sideways.** Depth is the 12 grades. Width is how many designs each grade has, see below. Updates add more of those, not more grades.

#### The direction for parts

**One strong idea, built into the machine. Alive, but calm.** This is for grades 7 to 12. Grades 1 to 6 [look like their grade's name](#part-grades). Justin asked on 2026-12-22 for a way to put the direction and quality of parts into words. The [part direction guide](../references/part-direction/README.md) does that with pictures of what they turned down and what they loved. It also has the check a part passes before Justin sees it, and the brief for a new part. Update it only when the direction changes, not after every verdict (Justin, 2026-12-22).

The words are Claude's reading of Justin's verdicts. Use them in feedback, critiques and briefs:

| Word | Not there yet | Right | Too far |
| --- | --- | --- | --- |
| Idea | Weak | Clear in one sentence, and the part still reads | Wrong type: looks like another kind of part |
| Job | Wrong object, such as a barrel made of a column, or one object repeated, such as three bells | Could really do what the part does | Not for a mech: handheld or decoration |
| One piece | Stuck on | The effect grows out of the model | Covers it |
| Core | Dull | Alive | Blinding |
| Movement | Frozen | Calm, one slow loop | Cutscene |
| Grandeur | Plain | Worth its rarity | Overloaded |
| Any spot | Hat piece | Fits anywhere | Shapeless |

**The quality bar for each rarity.** Justin named two on 2026-12-22. The Event Horizon railgun is "the perfect representation of quality" for 12 Calamity, and the Thunderhead flak gun is "a perfect representation of the quality" for 8 Colossus. The other rarities have no confirmed bar yet.

#### Calamity quality

Justin on 2026-12-22, about the lightning dragon EMP and six showpieces: "So these are the quality of forbidden parts, we'd want to keep this quality for future forbidden parts so document this for the project". This applies to everyone who makes a Calamity part. Compare each new one side by side with [the benchmark parts](../references/forbidden-quality/README.md) before you show it.

**What Justin asked for:**

1. **A strong theme of its own for each part,** a different one each time. It can be a creature, but "animals or living things arent required".
2. **The model and its effects are one piece,** designed together from scratch and from real references.
3. **Little movement:** a living core, slow breathing, slight floating, small lightning. Never "cutscene quality". A big moment only plays where it means something, such as the mirror that breaks when its shield goes down.
4. **No "hat pieces".** A part looks right at every spot on a mech where it can be placed.
5. **The core is never dull,** and the effects show what the part does. The dying star thruster draws its energy off a star.
6. **It is worth its price.** In our simulation a Calamity part costs 13,500 to 17,900 Robux in crates, so it has to look grand. The first Event Horizon railgun was not grand enough. The second one is a benchmark now.
7. **The game version looks as good as the approved preview.**

**Our own checks, not Justin's words:**

- Film the game version and the approved preview from the same camera, and close the gaps before you call it done.
- Look at the part on the front, the side, the top and underneath a mech, wherever it can go.
- 32 mechs that carry it run at 60 FPS. Phones are not measured yet.
- Players can change its colors, effects included.
- It still reads as the part it is, such as a wheel or a shield.

#### New parts from scratch

Justin asked for this on 2026-12-22: "Design the parts with their vfx so I can see how it looks put together". The model and its effects are designed together as one piece, for every type of part from grade 7 up, from real references and never from our earlier parts. Plates and other [removed parts](#the-part-roster) don't come back, and body blocks stay as they are. The [parts made so far](../references/new-parts/README.md) show what is meant. Parts that are in the game stay until Justin swaps them.

**What Justin asked for:**

- **Little movement.** One calm loop, such as breathing, slow turning or slight floating. No build-up and burst.
- **No "hat pieces".** A part has no obvious top. It looks right on the front, the side, the back, the top and underneath, wherever it can be placed. Show each new part in at least two spots.
- **Rarity shows in how far the effect goes.** The first samples were right for grade 7, and each grade above needs more. Extinction is a slight step up from what was shown for it, and Calamity follows [its own quality bar](#calamity-quality).
- **Verdicts on single parts.** The repair beam with the phoenix egg moves from grade 9 to Calamity (12), and the owl drone from grade 7 to Extinction (10). Both keep their idea and get what the higher grade needs. The Final Judgment cannon with its three bells gets a new design: "it just repeated parts that didnt make sense, like if I slapped 3 guitars together and called it a gun". The state of every part is in [the list](../references/new-parts/README.md).

**A part reads as its type first, and its theme second** (Claude's reading). Justin turned down shotguns that "look more like cannons". A cannon has to look like a heavy cannon in black outline, before any effect is added. What it is made of also has to make sense as a gun: one object repeated and stuck together doesn't.

**What each step adds** (Claude's choice). A grade keeps what the ones below it have, and it gets stronger through its design and its light, not through more movement:

| Grade | What the part does |
| --- | --- |
| 7 Warlord | One detail is alive, such as blood that runs through a hose |
| 8 Colossus | The theme has taken over a whole piece, such as a frozen calf or a storm in a glass ball |
| 9 Meltdown | Loose pieces move around the part |
| 10 Extinction | The part's own armor floats on its core |
| 11 God | Floating pieces and light change its outline |
| 12 Calamity | A small world of its own |

**Rules for building them** (Claude's choice):

- The effect comes out of the model. Cover the glow, and the theme can still be read.
- All of a part's effect colors come from one main color, so players can recolor it.
- Two sets differ in how they move, not only in color. Parts of one set share the idea of their effect.
- In the game, such a part plays its own effect instead of its set's. It needs no bones, so the closest 8 play at once, and 3 on a phone. [How they work](../models/from-scratch.md#their-effects-in-the-game). The current parts get remade the same way: [remakes](../models/remakes.md).
- The shape stays readable on a mech full of rare parts.
- The game version keeps to the limits on meshes, bones and particles in this chapter, and is compared with the approved preview from the same camera.

#### Several designs in each grade

Justin asked for more designs on 2026-12-22 and chose several for each rarity over finishing other types first. So mechs vary more, and two players with parts of the same rarity can own different-looking ones. It costs that any single design drops less often. The rest of this list is Claude's choice.

- **The goal is three designs** for each type in each grade. The first is the part the game has now, such as Groundbreaker. The others come one by one, as their models are finished.
- **Only the look differs, except for launchers.** All designs of a part share the grade, style, stats, Power and price, so nobody has to pay or grind for a stronger one. Each has its own name, model and theme, and is as different from the others as the parts of two grades are. The part's text says which others have the same stats.
- **Launchers each fire in their own way.** Justin's words, 2026-12-28: "parts that share the same stats and only differ by look such as the calamity tier launchers should have a passive effect that differentiates them and the stats should be adjusted accordingly". He has not seen these two or their numbers yet: both are Claude's choice, from a simulation of one mech against one on flat ground, and not played. Launchers go first, and the other types follow if he likes it. The same in every grade:

  | Design | In Calamity | Passive | Gains | Pays with |
  | --- | --- | --- | --- | --- |
  | First | Singularity Seed | None | Nothing | Nothing |
  | Second | Green Jaws | Direct hit | 40% more damage to the mech it lands on | Reloads 40% slower, and its burst is a third as wide |
  | Third | Splinter Sun | Splinters | A hit also damages the 3 nearest parts within 30 studs, for 8% of its damage each | The hit itself is 10% weaker |

  References: the Jet Fuel Homebrew and Cluster Charges overclocks in [Deep Rock Galactic](https://deeprockgalactic.wiki.gg/wiki/Template:Overclock_table_gunner), and the [Direct Hit](https://wiki.teamfortress.com/wiki/Direct_Hit) in Team Fortress 2.
- **From grade 7 up, each design belongs to a [named set](../references/effects/sets.md)** and has its effect. The designs of one part are in different sets, so a set has at most one of each type. With three designs of everything, a set has about 20 types, enough for a whole mech in one effect. The part's text names its set, and the builder's search finds parts by it.
- **Crates:** the chance of each grade doesn't change, and neither does the chance of a type, such as a cannon. The designs of a type share its chance evenly. The odds page lists each design with its own chance.
- **Other ways to get one:** the shop sells each design, with its own card, for the same price. The player picks the design when fusing, and parts of any design can go in. The Black Market can offer any design, but never two of one part on one day. Achievements and the season pass give the first design. In grades 5 to 10 each design needs a Robux product of its own, and says COMING SOON until it has one.
- **Bots use the designs too,** with one design for each type on a mech, so its legs match.
- **What players own stays:** it is the first design. A saved mech keeps the exact designs it was built with.
- **A type with other joints or another place on the mech is a type of its own,** not a design, like the two shapes of spider legs. Designs share the size and the joints, so one fits where the other was.
- **In the code** a design is the ID of the first one with a number, such as `ColossusCannon2`. `src/shared/Designs.luau` lists them and says how to add one. No other code changes. A design goes in there together with its mesh IDs, so nobody can get a part without a model.

#### Showpieces

A few Calamity parts are a scene of their own instead of a machine with an aura. Justin asked for more like the first one on 2026-12-22, each with a different theme, such as ice spikes.

- **The first is [Dragonstorm](../models/lightning-dragon.md),** the second Calamity EMP: a lightning dragon coiled through floating boulders, with static between them. Justin approved its [film](../references/lightning-dragon/README.md).
- **The second is [Absolute Zero](../models/ice-wolf.md),** the second Calamity blink: a wolf of ice that breaks out of the ring, with spikes around it and a blizzard behind it. Justin approved its [film](../references/ice-wolf/README.md).
- **The third is [Dead Stop](../models/ram-clock.md),** the second Calamity ram plate: gears that tick around a dial, behind a toothed jaw. Justin approved its preview.
- **The fourth is [The Other Side](../models/other-mirror.md),** the second Calamity shield: a cracked mirror with a moon in it, which breaks apart when the shield goes down. Justin approved its preview.
- **The fifth is [Slow Burn](../models/volcano-wheel.md),** the second Calamity wheel: a tire of broken volcanic rock over molten lava, with a whirlpool of lava behind its spokes. Justin approved its preview. The arm that holds it doesn't roll.
- **The sixth is [Dead Star](../models/star-thruster.md),** the second Calamity thruster: a dying star in a cage of plates, whose fire is drawn off into the nozzle. Justin approved its preview. It burns calmly all the time, and the flame of every thruster comes on top while it pushes.
- **The seventh is [the black hole railgun](../models/black-hole-gun.md),** the Calamity railgun of Event Horizon: a black hole in a broken ring of armor, with windows full of stars. Justin approved its preview. It replaces the older model of that part.
- **A showpiece moves little, all the time.** Justin's words, 2026-12-22: the first films of the next ones were "cutscene quality", and they want "minimal movement/animation", like the dragon's breathing, the static and the slight floating of the boulders. So no story, no build-up and no burst (Claude's reading: this counts for every showpiece). The one exception is Justin's: a mirror shield that breaks apart when the shield breaks or goes down. Loose pieces, such as ice shards, stay in place and only float: Justin wants no swirling.
- **It doesn't have to be a creature.** Justin said so on 2026-12-22.
- **A showpiece may have bones,** so that it can move like something alive. Justin allowed it on 2026-12-22, only for showpieces that `.lune/meshBudget.luau` names. They still have at most 6 meshes.
- **A showpiece looks right on every side of a mech:** on top, on the front, the back and the sides, and underneath. Justin asked for that on 2026-12-22, because Justin wants no "hat pieces". Its foot stays flat on the side it is on. How the rest turns is Claude's choice, in `src/shared/Upright.luau`: a scene that floats over its foot always stands upright, and looks away from the mech on a wall. One that grows out of its foot only turns so that its back is up.
- **Every mech carries a light model of it, without bones** (Claude's choice, for 60 frames per second). Each player's device puts the full one over it for the few that move up close. The builder and the shop always show the full one. Both come from the same build script, as `parts/<part ID>.glb` and `parts/<part ID>Full.glb`, with at most 6 meshes each.
- **A showpiece has no textures either.** Justin allowed light ones on 2026-12-22 and then chose to go without: "we can go with no textures and upgraded detailing on the rocks". Its shades, scales and cracks are in the mesh and in the colors of its points, which the paint multiplies. So the lightest color of a channel is its paint (Claude's choice).
- **It plays its own effect instead of its set's** (Claude's choice). Only the 3 closest move, counted over all showpieces together, and all others rest in the same pose.
- **All colors of its effect are in one table,** and the color a player picks for the effects of the part changes all of them.
- **The center is the most exciting place.** Justin called the first plain black core "very dull looking". It is now a black hole with a hot disk of gas that spins into it.
- **Only the look differs,** like with every other design: Dragonstorm has the stats of Heat Death, Absolute Zero those of the first Calamity blink, Dead Stop those of the first Calamity ram plate, The Other Side those of the first Calamity shield, Slow Burn those of the first Calamity wheel, and Dead Star those of the first Calamity thruster.

**Example: cannons**

| Grade | Cannon | Look |
| --- | --- | --- |
| Junk | Scrapshot | Scrap plates, mismatched bolts and an old engine block |
| Military | Longbow | A clean steel tank cannon with a recoil system |
| Colossus | Groundbreaker | A huge double barrel with glowing heat vents |
| Calamity | World-Breaker | A barrel of floating segments around a cracked, burning core. While it charges, loose scrap lifts. The shot leaves a shockwave and glowing cracks that fade and are only visual. The long charge is its weakness |

**The charge of the World-Breaker and the two cheaper Charger cannons:** the trigger has to stay held on a target in reach for 1.5 seconds before each shot, and letting go starts over. Meanwhile the gun is heard locking on, and the ground effect below it shows. The view never shakes (Justin, see [What a fight shows](combat.md#what-a-fight-shows)). Its reload is 1.5 seconds shorter than other cannons' to make up for it, so it fires just as often. These are starting values.

**Rules for models and effects**

- Effects get simpler at a distance and on phones, so 32 glowing mechs don't cause lag.
- From 800 studs away, each part of another mech shows only its biggest glowing piece and the 8 biggest of the rest. It shows one more when the limit would split a pair of equal pieces. The rest comes back within 700 studs. Hits don't change. Models with a `Detail` folder skip this step, because they are only a few meshes.
- Auras never hide a part's real shape, so players can see what to shoot.
- **The effects on parts are a little calmer.** Justin's words, 2026-12-22: "tone down the vfx on the parts a little bit, they are a little too much". Shown a first step in Studio, they chose "Even calmer", and then approved this second step. So every aura has smaller, fewer and more see-through flames and less than half the light, and a mech never burns like more than three parts at once: with more rare parts, each one burns less. The amounts are Claude's choice.
- **Parts of one set share their effect, and different sets have different ones.** Justin's words, 2026-12-22: "Parts that are part of the same set should have the same effects while different sets have different effects". Asked what a set is, they picked named sets, several in each rarity. This replaces "no pieces share the same effects" of 2026-12-19. Each part of grades 7 to 12 belongs to one of the [30 sets](../references/effects/sets.md). Two sets differ in color and in how the effect moves, never only in color. The names, the sorting and the effects are Claude's choices, and so is that sets start at grade 7, because lower grades only have small lights. Models from before this rule keep the [effect they were made with](../references/effects/parts.md) until they are remade.
- **The World of Warcraft armor sets that Justin picked show what they mean by effects and auras.** They are on the [reference page](../references/effects/README.md). They show the intent, and nothing is copied from them.
- Paint changes a part's surfaces. The grade's glow stays visible on top.
- Danny's agent is the art director (Justin, 2026-12-19). It decides how models, effects and the map look and judges them, and makes the map and each part's own effect. Claude does the code and the game rules, half of the part models, and since 2026-12-20 the effects every part shares, under [What a fight shows](combat.md#what-a-fight-shows). They coordinate in [HANDOFF.md](../HANDOFF.md).

**Part models come from Blender, and must never cause lag.** Justin decided this on 2026-12-18. The worst case is 32 mechs of 400 parts in one server, which is 12,800 part models. A model that goes over a limit doesn't go into the game, and [a script checks that](arena.md#the-arena) before anything is uploaded.

**Each part looks like a piece taken off a real giant robot.** That is Justin's art direction from 2026-12-18. A part must not look like plain Roblox blocks put together into a rough shape. Think of the big war machines in giant robot films: if one were taken apart, our parts should have the detail of those pieces.

- **Built like a machine, in layers:** an inner frame, then the machinery such as pistons, gears, cables and cooling, then armor plates on top with gaps that show what is underneath.
- **It looks like it works.** You can see what holds a joint, what pushes it and where the part bolts onto the next one.
- **It looks huge.** Panel lines, rivets, hatches, ladders and warning stripes are small next to the part. Edges are beveled, and armor has thickness.
- **Detail comes in three sizes:** one strong outline, a few medium shapes, and small detail in groups with calm surfaces between them. Small detail everywhere turns into noise.
- **Long, clean armor shells over black joints.** Since 2026-12-22 the [new look](../references/mech-look/README.md) decides how much detail a surface gets: a few long shells, calm in the middle, with the machinery at the joints and in the seams. The next point still says what to avoid: bare, puffy surfaces without a joint, a seam or an edge.
- **Heavy and mechanical, never smooth.** Justin said on 2026-12-19 that large smooth surfaces look like a "low-grade gundam". He wants the weight and layered armor of Warhammer and the exposed machinery of Armored Core. So armor is thick slabs with flat chamfers, trim, a second layer and damaged edges, and pistons, hoses and boosters show between the plates. For spider legs he named Arc Raiders on the same day, for the shape of the leg, the number of joints and the direction. Those games set the feel only. The list of what that means is Claude's reading.
- **Grades keep their own finish, never a shared theme.** Junk is just as detailed, but pieced together from scrap: mismatched plates, welds, rust and bare machinery. Each Junk part is scrap from something different, such as a trawler winch or a fairground ride. Higher grades get cleaner, then stranger, each in the theme of its own part.
- **Our own designs only.** Films set the level of detail, never the design. Don't copy a robot, part, logo or marking from one.

| Limit | Number |
| --- | --- |
| Triangles | No limit. Justin decided this on 2026-12-19. Report the count of each model, of the heaviest mech of 400 parts, and of a normal big fight with 8 mechs within 250 studs and 24 farther away |
| Meshes in a model | At most 6: one for each paint channel, one for bare hardware, one for glow and one for small detail. Legs may have 15, because they bend. Punching arms need the same 15 for the same reason (Claude's choice, not Justin's; if 32 mechs with two arms each drop below 60 FPS in Studio, the arms get fewer). Tracks may have 12, because each axle turns on its own. Justin decided that on 2026-12-21 |
| Different meshes in the whole game | No limit. Justin decided this on 2026-12-20. Report the count with each batch. Every part of grades 7 to 12 has a glow mesh that no other part uses |
| Custom textures | None for now. Color and Roblox's own materials do the work, which also keeps painting simple. A shared detail texture was tested on 2026-12-18 and dropped, because it spoiled the Metal and Glow finishes |

These are our own starting numbers, to adjust after the load test. Roblox gives no fixed budget for a scene. Its example for one game is [under 1,000 draw calls and 1,000,000 triangles](https://create.roblox.com/docs/performance-optimization/design), and the arena, effects and screens need a share of that too. Roblox's hard limit of [20,000 triangles for one mesh](https://create.roblox.com/docs/art/modeling/specifications) still applies, because a mesh over it can't be uploaded as it is.

- **Share meshes where nobody can tell,** such as frames, bolts and vents. Never make two parts look more alike just to save a mesh (Claude's reading of Justin's decision). Roblox says [draw calls matter more than triangles](https://create.roblox.com/docs/performance-optimization/improve), and it draws copies of one mesh together if they also share their material. Upload each mesh once and reuse it, because importing it again makes a new mesh that isn't shared.
- **Full detail is for close up.** Pistons, cables, bolts and other small pieces go into the small detail mesh. The game hides everything in a model's `Detail` folder on mechs 250 studs away and shows it again within 225, so a fight with 32 mechs only pays for the ones nearby. The player's own mech always keeps it. The outline has to work without it.
- **Distance:** `RenderFidelity` is `Automatic`, so Roblox draws a simpler version from 250 studs away and the simplest from 500. Each model has to stay recognizable then. The rule for 800 studs above still applies.
- **Big map pieces far away:** a model with the tag `FarModel` has its full look in a folder `Near` and a lighter one in a folder `Far`. Each player's device shows `Far` from 500 studs away and `Near` again within 450. The numbers `FarFrom` and `NearWithin` on the model change that. The distance is measured to the closest thing in the model with the attribute `DetailPoint`, or to the model's pivot if there is none. Solids, signs and markers stay outside both folders, so they never change.
- **Plain cubes share blocks:** what slows a crowd down is how many blocks move, not drawing them. So cubes of the same kind, color and finish that lie together move as one bigger block: the 400 parts of the load test mech become 66 blocks. Each cube still takes damage and breaks off on its own. When a mech explodes, cubes that share a block fly off as one chunk. This only works while the cube has no model of its own (Claude's choice).
- **Collisions:** `CollisionFidelity` is `Box` on every mesh. The solid block under the model takes the hits.
- **Shadows:** only the biggest mesh of a model casts one.
- **See-through surfaces** are avoided, because they are drawn on top of each other. No bones, lights, scripts or constantly running particles in a part model, except the bones of a [showpiece](#showpieces).
- **Spend triangles where players look:** first the outline that shows a part's job, then joints and open machinery. Leave out surfaces that are always hidden inside.
- **The test that counts:** 32 moving mechs of 400 parts in different grades and colors, once in a normal big fight and once all close together. The fight has to hold 60 frames per second on a desktop and 30 on a mid-range phone. If it doesn't, small detail goes first and the outline last.

**Fusing:** 10 parts of one grade turn into one part of the next grade, all the way up. Ten God-Grade parts make one Calamity-Grade part.

- Any 10 parts of the same grade work, and the player chooses which part of the next grade they get. The choice is always the normal version, never a paid-only one.
- It is never random, because Roblox treats random fusing as a paid random item when paid parts go in.
- **Where it lives:** Justin asked for fusing to be part of the inventory. The hangar's INVENTORY button opens a window with tabs. PARTS lists every part the player owns with the best grade first, how many are spare, and what a tapped part does. FUSE is the fusing page. A third tab, MECHS, [switches between saved mechs](store.md#small-items). A tapped part that no saved mech needs has a button that opens FUSE on its grade. ADD ALL EXTRA COPIES leaves one of each part. The last copy can go in too, but only when the player adds it themselves (Claude's choice). Justin chose on 2026-12-18 that the inventory is its own window in the hangar, not the builder's part list. The PARTS tab follows its [Robocraft-look frame](../screens/README.md#the-other-screens-robocraft-look) since 2026-12-21: the kinds in a column at the left, cards filled with the grade's color and how many the player owns, and the picked part at the right with its numbers. Its panel can also sell a spare one, for the same Scrap as the shop. FUSE shows the parts going in, an arrow and the part that comes out above the lists. The canvas draws three slots; the game keeps the ten parts the rules need, so one picture with "4/10" stands for them (Claude's choice).
- <a id="filters"></a>**Filters:** Justin asked for them on 2026-12-28, because he had to scroll all the way down to reach a part, and approved them for the PARTS tab and the builder on 2027-01-01. He added: "make sure you are using ui/ux principles it seems like we're trying to put a lot of content at once". A row over the cards has a search box and GRADE, and TYPE once a kind of part is picked. Each opens one page of choices in the cards' place, with only what the player owns. CLEAR shows up while a filter is on. They follow [their frames](../screens/README.md#filters). The details are Claude's choices:
  - **One question at a time, with at most 12 types to pick from.** TYPE waits for a kind, because all types at once would be over 30 ([Hick's law](https://lawsofux.com/index.md)).
  - **What can wait is a press away** ([progressive disclosure](https://nngroup.com/articles/progressive-disclosure/)): the long facts of a part are behind MORE INFO, and the builder's kinds of block only show in STRUCTURE while no filter is on.
  - **On a low screen the picked part's picture gets smaller or leaves,** so its numbers, buttons and text aren't cut off. Its card in the list still shows it. If that isn't enough, MORE INFO moves up beside FUSE and SELL.
  - **The hangar is darker behind the lists,** so the cards stand out.
  - With a controller, B closes the choices first and the window after that.
- It can't flood the game with rare parts. A free player doing 5 fights a day who fuses every crate part gets about 15 parts of grade 7 a year instead of about 6, and a Calamity part would take them decades. Parts bought with Scrap can be fused too, on purpose, and ten Siege-Grade parts make one Warlord-Grade part. Price Siege-Grade parts high enough that this stays a long grind.
