# One effect for each high-grade part

**Only for models made before 2026-12-22.** Since then, parts of one set share their effect: see [sets.md](sets.md). Don't design new effects here.

Justin's words, 2026-12-19: "no pieces share the same effects otherwise it just looks cheap and like we didn't put thought into it".

So each of the 210 parts of grades 7 to 12 has its own effect here, built from what the part is and what its name says. These are Claude's designs, to change when a better idea comes up while making the part. `tests/effects.luau` fails if a part is missing here or two parts have the same or nearly the same effect.

- **The glow** is part of the model: a mesh of its own, which no other part uses. It always shows, on every copy, also on phones.
- **The movement** is the part's own `Wake` in `GradeEffects`. Only the best part of each mech shows it.
- **How it moves is free:** beams, trails and particles only have to give that impression. If an effect needs the code to move something, Danny's agent asks for it.
- Grades 10 to 12 also have their own effect where a hit lands. Those are in the last table.

## Legs

| Part | The glow | The movement |
| --- | --- | --- |
| Conqueror Leg | Three orange slashes down the outside of the shin, like kill marks cut with a torch | Sparks fall out of the slashes in uneven showers |
| Titan Leg | A furnace door in the thigh with fire behind its bars | Heat shimmer and a puff of soot from the top of the door |
| Quake Leg | A seismograph line in amber that zigzags around the ankle spring | Three low arcs pulse around the boot |
| Tyrant Leg | Toxic green marrow showing through broken openings in a bone-like shin | Thick drops run down and drip off the heel |
| Pilgrim of God | Small candle flames in niches up the calf, warm white | Thin straight threads of incense smoke |
| Worldstrider | The inside of the leg is a night sky with stars, seen through a long slit | Stars slip out of the slit and stay hanging where the leg was |

## Reverse-joint legs

| Part | The glow | The movement |
| --- | --- | --- |
| Raider's Haul | Looted coins and ingots, red hot, packed behind a grille at the knee | Single glowing flakes pop out between the bars |
| Canyon Leaper | Layers of rust-red and yellow light across the thigh, like rock strata | Dust in the same two colors trails off the knee |
| Tremor Talon | Claws hot at their tips, fading to dark at the root | Gravel floats up around the claws and drops again |
| Raptor Leg | One slit-pupil eye, yellow, set in the side of the knee | The eye leaves a thin curved streak as the leg swings |
| Angel's Leap | Folded feathers of pale gold light behind the shin | Single feathers come loose and float down slowly |
| Gravity's End | A violet bead hanging free in a gap where the knee should be | Specks fall upward toward the bead and vanish in it |

## Quadruped legs

| Part | The glow | The movement |
| --- | --- | --- |
| War Elephant | Burning orange seams across a near black leg | A small orange flame licks up the back of the blade, with embers |
| Hanging Mountain | Teal light in the joints of green armor | Turquoise fire and pale sparks trail off the raised tip |
| Tectonic Leg | Lava red cracks around black shells | Red heat flares over the shin and throws off cinders |
| Mammoth Leg | A column of pale ice inside floating bone plates | Frosty blue-white blaze, snow-white sparks, bone shards hanging above, icy double ring at the foot |
| Floating Temple | Bright blue core behind white and gold plates | Deep blue fire with golden sparks, white shards in the air, two shining circles on the ground |
| Fifth Horseman | Sick pale green light between black pieces | Ghostly green burning, black splinters adrift, corpse-pale rings under the claws |

## Spider legs

| Part | The glow | The movement |
| --- | --- | --- |
| Warband Crawler | Red war banners of light on a short pole over the hip | The banners flap behind the hip |
| Goliath Crawler | Glowing rivets, thumb-thick, around the swollen joints | Rivets flare one after the other along the leg |
| Plague Crawler | Swollen yellow-green blisters along the upper leg | One blister vents spores, on its own time |
| Last Swarm | A honeycomb with a dull orange light deep inside the hip | Tiny sparks crawl and buzz around the openings like insects |
| Seraph Crawler | Six thin wings of white light folded flat against the thigh | The wings open and close a little, one pair after the other |
| Nightmare Crawler | Many small red pupils that open along the dark thigh | The pupils blink at different times. Black smoke leaks from one eye, also while it is open |

## Roller-skating legs

| Part | The glow | The movement |
| --- | --- | --- |
| Blitz Skate | A yellow lightning fork running from the calf to the axle | Short jagged flashes from the axle to the ground |
| Boulder Runner | Wheels like round boulders with cyan rings ground into them | Chips of stone fly off backward |
| Fault Skater | The heel blade glows white along a chipped cutting edge | It leaves a cracked orange line on the ground that cools down |
| Fossil Fuel | Black oil with a rainbow sheen behind a round gauge glass | The oil burns off as a low, sooty flame at the heel |
| Winged Sandal | A pair of small golden wings at the ankle | The wings beat fast while it moves, shedding glitter |
| Forbidden Speed | Wheels that are only blurred rings of magenta light, without spokes | Copies of the foot in magenta, left behind for a moment |

## Wheels

| Part | The glow | The movement |
| --- | --- | --- |
| War Chariot | Scythe blades on the hub, red at the cutting side | The blades draw thin red circles as they turn |
| Millstone | Spiral grooves in a stone disc with warm light at the bottom | Glowing flour-fine dust falls out below |
| Ruin Roller | Broken pillars and bricks crushed into the tire, hot where they broke | Bricks crumble off the back and fade |
| Comet Wheel | An ice-white ball as the hub | A long blue-white tail that always points away from where it goes |
| Sun Disc | A golden sun face with pointed rays as spokes | The rays lengthen and shorten like a slow pulse |
| Wheel of Endings | A clock face without hands, its numerals burning dark red | The numerals go out one by one, then all light up again |

## Tracks

| Part | The glow | The movement |
| --- | --- | --- |
| Warpath | Painted handprints along the side that burn orange | The handprints smear backward into streaks |
| Glacier Tread | Deep blue cracks in plates of packed ice | Snow blows off the upper run |
| Earthgrinder | A toothed roller in front with a white-hot line where it grinds | Fans of sparks like an angle grinder |
| Extinction March | Footprints of extinct animals pressed into each link, green inside | Each print glows brightest at the front and dies toward the back |
| Pilgrimage | A row of hanging lamps under the fender | The lamps swing, and their light sways on the side plates |
| Scorched Path | Charcoal skirts with embers glowing inside the burned holes | The ground behind it smolders in two black strips |

## Hover pads

| Part | The glow | The movement |
| --- | --- | --- |
| Banner Wind | Torn ribbons of crimson light tied to the rim | The ribbons stream in the downdraft |
| Cyclone Pad | A turquoise funnel standing in the fan opening | The funnel twists and pulls dust up from the ground |
| Hurricane Pad | Swept vents with storm-gray light and one bright slit each | Rain-like streaks shoot out flat at the back |
| Dead Sky | A dim, dying red sun under a smoked glass dome | Ash falls from the rim without any wind |
| Ascension | Golden steps of light stacked below the pad, each smaller than the last | The steps rise up into the pad one at a time |
| Weightless Void | A hole of pure black with a thin violet rim instead of a fan | Light bends and slides into the hole in a spiral |

## Cannons

| Part | The glow | The movement |
| --- | --- | --- |
| Warcry | An open brass mouth around the muzzle with a glowing throat | Ripples like a shout run forward off the lips |
| Groundbreaker | Two rows of teal heat vents along the double barrel, like gills | Steam pulses out along the gills in turn |
| Cataclysm Cannon | The barrel has split open along its top, and magma shows inside | Magma bubbles over the split and drips off the side |
| Dinosaur Killer | A meteor the size of a fist held in the sight, burning at its front | The meteor sheds a smoke trail backward over the barrel |
| Wrath | Seven white seals on the drum, each with its own sign | The seal in line with the barrel breaks into light and grows back |
| World-Breaker | Barrel segments floating around a cracked, burning core | Light drifts apart and snaps back around the segments, which stay where they are |

## Machine guns

| Part | The glow | The movement |
| --- | --- | --- |
| War Drum | A round skin stretched over the breech, lit orange from behind | Dust hops on the skin in a steady beat |
| Thunderhead | A dark cloud in a glass shell box, with sheet lightning in it | Single forks of lightning jump from the box to the barrel |
| Firestorm | A spiral flame inside a slotted cooling jacket | Fire whirls out of the slots like a small tornado |
| Ash Rain | A cold gray barrel, orange only around its vent holes, like a burned log | Large soft ash flakes sink down from it |
| Thousand Prayers | Rows of tiny gold letters written around the thick barrel | The letters travel along the barrel and fly off the muzzle |
| Endless Scream | Stretched faces of pale light caught between the turning barrels | A thin wailing wisp winds off each barrel tip, and turns with the barrels |

## Railguns

| Part | The glow | The movement |
| --- | --- | --- |
| Decree | A wax-red seal stamped on the breech, lit from behind | A ribbon of red light unrolls from the seal and burns away at its end |
| Spine of the Mountain | Pale blue vertebrae along the top rail, brightest at the joints | A slow wave of light travels from the breech to the muzzle, one vertebra at a time |
| Stormline | A thin white line between the rails that forks like lightning near the muzzle | Small forks jump from rail to rail and leave the smell of a storm as grey wisps |
| Last Light | A low orange sun sunk halfway into the breech | Long shadows of the rails sweep slowly around the barrel |
| Judgment Bolt | A golden scale engraved on each side, both pans glowing | The pans tip to one side and settle level again |
| Null Lance | The gap between the rails is a strip of nothing, with a violet edge | Light near the muzzle bends into the gap and vanishes |

## Scatterguns

| Part | The glow | The movement |
| --- | --- | --- |
| Rabble Rouser | A megaphone grille around the muzzle that glows hot yellow | Rings of sound roll off the grille, wobbling |
| Rockslide | Grey boulders wedged into the barrel shroud, with ember-orange seams between them | Pebbles roll down the barrel and drop off the muzzle |
| Shrapnel Storm | Red-hot metal splinters stuck in the barrel shroud | Splinters orbit the muzzle fast and fling off sideways |
| Bone Rain | Chalk-white teeth set around the muzzle rim, faintly lit | Bone dust trickles from between the teeth |
| Thunderclap | Two cupped hands of pale gold around the bell muzzle | The hands pull apart and clap shut with a ring of air |
| Zero Hour | A single unblinking red pilot lamp behind a cracked glass dome on the drum | The lamp dims almost to black, then flares so hard the dome rattles |

## Splash launchers

| Part | The glow | The movement |
| --- | --- | --- |
| Warlord's Welcome | A wreath of crimson banners painted in light around the tube | The banners flap as if in wind, though nothing else moves |
| Eruptor | Lava-orange vents down both flanks of the cylinder | Each vent coughs a small smoke ring in turn |
| Firebloom | Petal-shaped plates around the muzzle, glowing from pink at the root to yellow at the tip | The petals open wide and fold shut like a flower breathing |
| Ashfall | A dull ember bed under a grate on top | Grey flakes rise from the grate and sink again around the tube |
| Chorus of Suns | Five small golden suns in the chambers of the cylinder | The suns swell and shrink one after another, like voices taking turns |
| Singularity Seed | One black bead in a glass shell, ringed by a hair-thin violet halo | Dust spirals inward toward the bead and never arrives |

## Mortars

| Part | The glow | The movement |
| --- | --- | --- |
| Tribute | Gold coins melted into the base plate, still glowing | A gold coin flips up across the three crowns, one beat apart |
| Skyfall | The bore shows a patch of bright daytime sky | Small clouds drift around the rim of the bore |
| Hailfire | Burning hailstones frozen inside a clear tube wall | Embers drop between the bars and flare at the base |
| Sky Burial | A circle of pale feathers of light around the bore | Two split feathers rise from the bore |
| Hammer of Heaven | Two stars on the hammer, which stays cocked over the bore | Light from the two stars strikes the rim |
| Rain of Ruin | Two dark cracks at the base that catch the streaks | Three streams run down each side and pool in the two cracks |

## Flak

| Part | The glow | The movement |
| --- | --- | --- |
| Vulture's Bane | A ring of hooked talons around the barrels, each tipped in dull green | Black feathers of smoke peel off the talons and spin away |
| Cloudbreaker | A wedge of hard white light between the two barrels, like a gap in overcast | Mist gathers above the muzzles and gets split down its middle |
| Meteor Shower | Four barrel mouths lit teal, each with a short frozen tail behind it | The tails stretch backward and shorten, never together |
| Empty Sky | A pale grey ring sight with nothing in it, lit along its inner rim | The rim darkens in one spot that crawls around the circle |
| Lightkeeper | The Fresnel lens in the lantern room, warm gold behind its glazing bars | A beam sweeps slowly round from the lens, and gold motes drift up past the roof |
| Icarus | Wax-yellow drips hardened down the barrels, glowing warm from inside | Fresh drips melt off, fall a short way and harden in the air |

## Missiles

| Part | The glow | The movement |
| --- | --- | --- |
| Ultimatum | A black scroll case bolted on top with a blood-red wax ribbon glowing through its seam | The case cracks open a finger wide, red spills out, and it shuts |
| Stormchaser | Blue-white radar sweeps drawn on a round glass plate | A bright wedge circles the plate and leaves a fading trail |
| Doomsayer | An open mouth cut into the tube cover, orange deep in its throat | Smoke drifts out of the mouth in slow words that fall apart |
| No Escape | A cage of thin green laser bars around the dish | The bars slide closer together and spring back |
| Seraph's Arrow | Six narrow wings of white gold folded along the tubes | The wings unfold one pair after another and fold again |
| Inevitable | A plain grey hourglass set in the box, with sand that glows as it falls | The hourglass turns over by itself whenever it runs out |

## Seekers

| Part | The glow | The movement |
| --- | --- | --- |
| Bounty Hunter | A wanted poster edged with hot paper on the revolver’s upper shell | A short fuse of light follows the four edges of the notice |
| Long Shadow | Two amber streaks below the antenna and a gilded blade at the back | Both streaks flash twice before the trailing blade glints |
| Plague of Locusts | Three rows of yellow-green facets around a black pupil | Nine tiny highlights skip outward in staggered groups across the compound eye |
| Carrion Swarm | Scattered red cells in the open mouth of a hornet nest | A red blink walks around the six chambers closest to the central muzzle |
| Fathom | Four sea-blue ports in the diving helmet behind the mount | A plume of light escapes from the crown while the three lower valves breathe in sequence |
| Fate | Six violet pips on the tilted rear die and a single pip beside the barrel | The six lights count down to a single flash on the small die |

## Drones

| Part | The glow | The movement |
| --- | --- | --- |
| War Hawk | Two hooded amber lamps under a ragged crest of banner cloth | The cloth snaps as if in a dive, and the lamps narrow to slits |
| Thunderbird | Storm-blue feathers of sheet metal with white veins between them | A vein flashes from wingtip to wingtip, and the feathers ruffle after it |
| Evil Eye | A blue glass bead with rings of white, pale blue and black at its middle | The rings drift off-center toward whoever is nearest and settle again |
| Last Witness | A cracked camera lens with a small red recording lamp beside it | The lamp blinks, and a thin strip of film spools out and back in |
| Guardian Angel | A thin halo of warm gold that hangs above the hull without touching it | The halo tilts slowly, and two faint wings of haze open under it |
| Familiar | A pair of slit pupils, sickly green, in a hull as black as soot | The pupils blink one after the other, and smoke curls off like a tail |

## Repair beams

| Part | The glow | The movement |
| --- | --- | --- |
| Lifeline | A green rope winds through three lifebuoys along the rod | Five knots of green light run from the spool toward the end of the line |
| Heart of the Mountain | A rose crystal held between the prongs of the emitter | Opposite facets on the crystal brighten in pairs like a heartbeat |
| Phoenix Thread | Nine copper threads pulled through smaller and smaller rings | Sparks race in turn down the tapered threads toward the needle |
| Last Rites | A pale blue flame points out between closed silver petals | A white wick splits into two flickering tongues just beyond the petals |
| Aqua Vitae | A tank full of mint spirit and a glass safe under the barrel | Twin drops slide down the side windows while three wisps rise off the copper cap |
| Lazarus | Two pale seams at the mouth and a pair of watching eyes behind | The eyes open before a band of light travels across both seams and out of the mouth |

## Blades

| Part | The glow | The movement |
| --- | --- | --- |
| Headhunter | A red notch line near the edge, one notch for each head | A red bead runs along the edge from hilt to tip |
| Mountain Cleaver | A vein of raw gold-green ore through the thick back | Glints wander through the ore |
| Faultcutter | Saw teeth that are separate hot shards with gaps between | Hot light jumps from shard to shard, out of order |
| Last Harvest | Wheat ears etched through the cutouts, glowing pale straw yellow | Chaff lifts off and blows away in one direction |
| Divine Verdict | A balance scale set in the blade, one pan bright and one dark | The scale tips, and the bright side sends a clean glint down the edge |
| Reality Cutter | The edge is a tear with a sky of wrong colors behind it | The tear leaves slits in the air that close again |

## Fists

| Part | The glow | The movement |
| --- | --- | --- |
| Warlord's Fist | A branded sigil on the knuckles, like a hot iron stamp | The brand cools to dark and flares up again |
| Titan Fist | Molten metal filling the gaps between the fingers | Gold drops squeeze out between the fingers |
| Earthshaker | Concentric rings sunk in the striking face, amber | The rings light up from the middle outward |
| Impact Event | A glowing crater with raised edges in the front | Debris hangs around the crater as if time had stopped |
| Smite | A short vertical bolt of white gold standing on the back of the hand | The bolt flickers into a new shape each time |
| Final Blow | A dark fist with a heart of red light beating inside its palm | Each beat sends a faint shiver of red through the wrist |

## CPUs

| Part | The glow | The movement |
| --- | --- | --- |
| Overlord Core | A crown of orange prongs around an open core | Small arcs run around the crown from prong to prong |
| Titan Mind | Brain-like folds of teal light behind a narrow window | A wave of brightness wanders through the folds |
| Doom Engine | A countdown of glowing bars on the fins, yellow to red | Four bars count down, then it vents hot steam and starts over |
| Last Thought | One single weak spark in a big empty cage | The spark goes almost out, then catches again |
| Oracle | Three golden rings around a calm white eye | The rings turn in different directions, and the eye looks slowly around |
| The Unthinkable | Impossible angles: a cube that seems inside out, in deep purple | The cube folds through itself without end |

## Frames

| Part | The glow | The movement |
| --- | --- | --- |
| Iron Throne | Swords welded into the truss, their points hot | A dull shine climbs from the grips to the points |
| Colossus Core | A bolted round hatch with turquoise light around its seal | The seal hisses small jets to all sides |
| Faultline Frame | One jagged crack across all four sides, lava orange | Heat widens along the crack and narrows again |
| Fossil Frame | An ammonite spiral set in stone, glowing mint green | Light runs inward along the spiral |
| Halo Frame | A thin white-gold hoop floating around the truss | The hoop tilts slowly like a spinning coin |
| Null Frame | Corners that are missing, with only dotted white lines where they should be | The dots blink off and on, like a broken drawing |

## Plates

| Part | The glow | The movement |
| --- | --- | --- |
| Warpaint | Three-finger stripes of red paint that light up at their wet edges | The stripes run a little, like fresh paint |
| Mountain Plate | A ridge line with a cold sunrise glow behind the peaks | Thin clouds slide past the peaks |
| Shatterplate | Broken glass pieces held apart, each with an orange rim | The seams between the pieces shiver with light |
| Extinct Shell | Growth rings on a turtle-like shell, olive light in the grooves | A slow ripple goes from the center scale to the border |
| Aegis | The golden rim surrounds two glowing eyes between the snakes | Both eyes flash together and leave a white streak toward each temple |
| Event Horizon | An eclipse ring breaks into a bright bead above the black disc | An orange crest chases the bead around the edge of the eclipse |

## Ram plates

| Part | The glow | The movement |
| --- | --- | --- |
| Skullcracker | A row of teeth with glowing gums | Sparks jump out between the teeth, as if they were grinding |
| Avalanche | Snow piled behind the wedge, lit pale cyan from below | Loose snow slides over the top edge |
| Landslide | Layers of broken slate with ocher light between them | Bands of light drop along the slate, one layer after the other |
| Meteor Plow | A blunt nose burned white by re-entry, black behind it | A curved bow wave of plasma stands in front |
| Judgment | A line of light runs down the sword between two uneven pans | The groove flashes twice while the scales answer in turn |
| Continent Splitter | The blade stands between the two hot faces of a split globe | Fire climbs both edges of the fault in four steps |

## Beams

| Part | The glow | The movement |
| --- | --- | --- |
| Warlord's Yoke | Hot chain links wrapped around both end weights | A wisp of smoke rises from each hot link |
| Atlas Beam | A small teal globe carried in the middle of the truss | Five tiny lights travel around the globe |
| Faultline Beam | The beam is broken in three places and held by glowing staples | The staples flash when the pieces shift |
| Spine of the Last | Vertebrae with a pale green cord through them | A nerve signal shoots along the cord |
| Pillar of Heaven | Fluted marble with light rising in every groove | The light climbs the grooves in slow drops |
| Broken Axis | A pole snapped in two, with wild compass lines between the halves | The lines whip around, trying to join the halves |

## Hinges

| Part | The glow | The movement |
| --- | --- | --- |
| Warlord's Wrist | A spiked cuff with a red band below the spikes | The band tightens in steps, like a ratchet |
| Titan Knuckle | A huge pin with a hot cross-shaped slot in its head | Grease smokes around the pin |
| Fracture Hinge | An X-ray look: white break lines in a dark joint | The break lines knit together and crack again |
| Amber Joint | Honey-colored amber with an insect shape in it | Light moves through the amber like a lamp behind it |
| Gate of Heaven | Two tiny double doors, with bright white light in the gap | Gates of light move over the doors, which stay where they are |
| Hinge of Fate | Three threads, gold, gray and red, wound around the pin | The three threads wind in alternating directions, and a break travels around each one |

## Ball joints

| Part | The glow | The movement |
| --- | --- | --- |
| Warlord's Shoulder | A round shield with a burning rim over the ball | Fire runs around the rim like a lit fuse |
| Planet Socket | A banded gas planet as the ball, in teal and cream | The bands drift, and a storm spot passes by |
| Rupture Socket | The cup has burst, with orange light in star-shaped tears | Pressure hisses out of the tears one by one |
| Orbit Socket | Crossed orbit lines around a small dark ball | Dots race along the orbit lines |
| Celestial Sphere | A glass star chart with golden constellations | One constellation after another lights up |
| Black Pearl | A glossy black pearl with a moving violet shine | Dark water seems to ripple under the pearl |

## Arms

| Part | The glow | The movement |
| --- | --- | --- |
| Conqueror Arm | A laurel wreath of hot metal leaves around the cables | Leaf-shaped embers drop from the wreath |
| Titan Arm | Muscle-like strands of glowing cable under the armor | Light runs down the cables, one by one |
| Cataclysm Arm | A cracked pressure pipe along the piston with yellow light in it | Steam whistles out in bursts of different length |
| Reaper Arm | Long finger bones lit from inside in ghostly green | A ragged sleeve of dark mist trails below the forearm |
| Hand of God | Fine golden lines like those in a palm, over the whole forearm | The fingertips leave soft white lines in the air |
| Forbidden Reach | Binding seals of dark red script around the arm, half torn off | The loose strips flutter and burn at their ends |

## Tails

| Part | The glow | The movement |
| --- | --- | --- |
| Warlord's Whip | A thin molten cord that runs out of the last link | The end cracks with a small flash |
| Leviathan Tail | Deep-sea lights in two rows along the sides | The lights blink in waves toward the fin |
| Aftershock | Plates that stand up along the back, red between them | Bands of light run down the plates toward the tip |
| Meteor Trail | Small burning rocks tied into the cable | Each rock pulls a smoke thread of its own |
| Serpent of Heaven | Pearl-white scales with a golden line down the back | A bright scale pattern slithers from root to tip |
| Ouroboros | A snake head at the end that bites a ring of green fire | The ring of fire rolls through its jaws |

## Blinks

| Part | The glow | The movement |
| --- | --- | --- |
| Ambush | Two narrow amber slits in the cage, like eyes in tall grass | The slits close, and open again a hand's width to the side |
| Seven-League Boot | A boot print of turquoise light pressed into the top plate | A second print appears ahead of the first and fades |
| Rift Jumper | A jagged tear across the middle of the coil ring, magenta inside | The tear zips shut from one end and rips open from the other |
| Vanishing Point | Fine silver perspective lines on every face that meet in the empty middle | The lines slide inward and are replaced from the corners |
| Pillar of Light | A thin shaft of warm daylight standing in the middle of the cage | The shaft widens until it fills the cage, then narrows to a thread |
| Elsewhere | The middle of the ring shows a different place, in washed-out colors | The view changes to somewhere new every few seconds |

## EMPs

| Part | The glow | The movement |
| --- | --- | --- |
| Silencer | A coil tower wrapped in a muffling sleeve, indigo showing at its seams | The indigo sinks from the top of the tower down to its foot |
| Thunderstone | A dark flint wedge under the dome with one bright vein | The vein flickers, and a faint crackle walks around the dome |
| Solar Flare | A small disc the color of a hot coal, with a bright rim | Arcs loop up from the rim and fall back onto the disc |
| Dead Air | A dish full of grey static, like an untuned screen | The static freezes for a moment and starts again |
| Hush | One raised finger of ivory light in front of the dome | Soft rings travel inward toward the finger and disappear |
| Heat Death | The tower fades from dull red at its base to nothing at its tip | The red creeps lower and lower, then the base is relit |

## Thrusters

| Part | The glow | The movement |
| --- | --- | --- |
| Warhorse | Flared nostrils with orange light, one on each side of the nozzle | Two trails of smoke, side by side, like breath in the cold |
| Volcano Vent | A crater nozzle with a lava lake in it | Blobs of lava are thrown up and fall back |
| Eruption | Fuel lines swollen with yellow light, about to burst | Flames break out beside the nozzle, never in the same place |
| Falling Star | A five-pointed intake with cold silver light | A shower of silver needles streams behind |
| Wings of Light | Two long blades of light instead of a flame | The blades trail behind the mech and spread with its speed, so also while it coasts |
| Starburner | A tiny blue-white star held in three black clamps | Loops of plasma rise from the star and bend back |

## Hover stabilizers

| Part | The glow | The movement |
| --- | --- | --- |
| War Compass | A needle made of a red-hot spearhead over a dark dial | The needle swings wildly, then stops and trembles |
| Keystone | An arch of stones with teal joints around the ring | A light sinks from the top of the arch and rises again |
| Eye of the Storm | A calm bright pupil with swirling gray-orange cloud around it | The cloud wall turns while the middle stays still |
| Still Point | One frozen drop of mint light in the middle of two rings | Everything near the drop hangs motionless for a moment |
| Divine Balance | Two golden weights on a beam over the drum | Two light rings mark the weights and move against each other |
| Dead Center | A target of thin crimson circles with nothing in its middle | Five rings pulse one after another, from the rim to the middle |

## Shields

| Part | The glow | The movement |
| --- | --- | --- |
| Warlord's Ward | A folded war fan with embers along its ribs | The fan opens a rib at a time |
| Mountain Heart | A rough teal geode in a split rock | Light in the geode swells and sinks like slow breathing |
| Stormwall | A wall of small lightning rods on the dish | A curtain of sparks hangs between the rods |
| Amber Shell | Layers of hardened resin with trapped air bubbles | The bubbles creep upward through the resin |
| Sanctuary | Twenty-one eyes glow in two rows of peacock feathers | Blue glints move from the crest out to both tips of the fan |
| Untouchable | A pink heart beats inside the bell above the luminous skirt | A trail circles the rim while the heart pulses twice |

## Where hits land, grades 10 to 12

| Part | What a hit leaves |
| --- | --- |
| Dinosaur Killer | Dust billows up with chunks of rock in it |
| Wrath | A white flash straight out of the surface, then a seal that fades in on it and glows |
| World-Breaker | A shockwave and glowing cracks, as the design doc describes |
| Ash Rain | A soft gray puff, then a round hole that smolders at its rim |
| Thousand Prayers | Strokes of gold letters scatter from the spot and go out |
| Endless Scream | A pale mask fades in on the surface and tears apart |
| Impact Event | Broken rock is thrown out of a low ring of dust |
| Smite | Lightning branches flat over the surface in white gold |
| Final Blow | One red ring that beats twice like a heart |
| Last Light | A sunset-colored hole with long dark rays around it that fade last |
| Judgment Bolt | A golden weight mark pressed into the surface, level and sharp |
| Null Lance | A clean round hole with a violet rim, and nothing behind it for a moment |
| Bone Rain | A handful of small white chips stuck in the surface, dusting off |
| Thunderclap | Pale gold ripples across the surface, as from a slap |
| Zero Hour | Every pellet hole stays dark for a breath, then all of them flare red together |
| Ashfall | A grey bloom that settles as a thick layer of flakes |
| Chorus of Suns | A golden ball that swells, hums and collapses to a spark |
| Singularity Seed | Everything nearby leans toward one black point, then a violet snap outward |
| Sky Burial | A column of pale feathers shoots up from the spot |
| Hammer of Heaven | A white square stamp, as if struck flat, with a ringing halo |
| Rain of Ruin | Many small red splashes around the spot, one after another |
| Empty Sky | A dirty grey puff with a clean round gap in its middle |
| Lightkeeper | A white flash, then one gold beam sweeps once around the burst and goes out |
| Icarus | A burst of wax-yellow droplets that harden and fall as crumbs |
| No Escape | Green bars snap shut around the spot and shatter |
| Seraph's Arrow | A white gold wing shape flares open on the surface and folds away |
| Inevitable | A little heap of glowing sand that runs out through nothing |
| Carrion Swarm | Red dots land around the spot and crawl off |
| Fathom | A ring of bubbles bursts out from the spot and rises |
| Fate | Violet pips appear on the surface in a neat square and wink out |
| Last Witness | A frame of white corners snaps around the spot like a photograph and burns away |
| Guardian Angel | A small gold feather drifts down onto the surface and melts into it |
| Familiar | Green paw prints of smoke walk a few steps from the spot and vanish |
| Last Rites | A blue-white wick flame stands on the mended part for a breath |
| Aqua Vitae | Mint rings rise around the mended seam in a puff of steam |
| Lazarus | Linen-white strips wrap the mended part and sink into it |
