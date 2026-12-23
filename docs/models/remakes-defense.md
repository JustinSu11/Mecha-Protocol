# Remade ram plates, shields, EMP and blink parts

These 45 belong to the [parts remade from the parts guide](remakes.md) and are built the same way. The ideas, models and effects are Claude's choice. Each look goes through the review that Justin asked for on 2026-12-22.

![All 45 game models up close](remakes-defense.jpg)

A part plays its new effect only once its new model is in the place. The table counts the triangles on every mech and up close.

## Ram plates

Effects: `src/shared/RemakeRams.luau`

| Part | Idea | Triangles |
| --- | --- | --- |
| Snowplow, `JunkRamPlate` | A city snowplow blade: two curved wings in a V, a worn steel edge along the top and the bottom, trip springs and push arms behind, a road sign riveted over a hole | 9,134 / 62,655 |
| Bull Bar, `SalvageRamPlate` | A truck's bull bar: fat chrome tubes bent around a radiator grille, winch with cable and hook in the middle, four round rally lamps, a skid plate above and below | 9,062 / 60,828 |
| Road Grader, `StreetRamPlate` | The long curved blade of a road grader on its big toothed turning ring, ripper teeth along both edges, hydraulic cylinders | 9,208 / 53,995 |
| Crowd Breaker, `RiotRamPlate` | The wedge of a police water cannon truck: a steel keel in the middle, two swept wings of thick scratched clear shield with steel mesh, two water nozzles | 8,980 / 53,318 |
| Mine Plow, `MilitaryRamPlate` | A tank's mine plow: two combs of long curved steel tines, one on each side, with a skid shoe between, chains and a folded marker flag | 9,193 / 68,821 |
| Gate Crusher, `SiegeRamPlate` | A battering ram: a bundle of iron-bound timber beams hung on chains in a heavy frame, with a square iron head of blunt pyramids | 8,970 / 64,512 |
| Avalanche, `ColossusRamPlate` | The pointed steel stem of an icebreaker between blue ice that grows past its ribs | 8,952 / 50,855 |
| Landslide, `CataclysmRamPlate` | A mass of tilted rock with a glowing seam, held by torn beams and nets | 8,986 / 48,009 |
| Meteor Plow, `ExtinctionRamPlate` | A blunt heat shield prow with 18 large black tiles and fire in the gaps | 8,986 / 49,097 |
| Judgment, `GodRamPlate` | A minting die the size of a wall: what it hits gets the verdict stamped into it. A round steel stamp with a deep relief (scales in a wreath of rays) in white and gold armor, its collar broken into floating pieces | 11,917 / 65,327 |
| Continent Splitter, `ForbiddenRamPlate` | Two small continents being driven apart by a black steel wedge: mountains with snow, coast, a dark sea that pours into the rift, tiny city lights | 8,890 / 74,098 |

## Shields

Effects: `src/shared/RemakeShields.luau`

| Part | Idea | Triangles |
| --- | --- | --- |
| Microwave, `JunkShield` | A microwave oven, gutted and turned into a field generator: door with a mesh window, magnetron and copper windings hanging out, foil, a roll cage of bent pipe | 8,961 / 66,916 |
| Satellite Dish, `SalvageShield` | A big dish patched from several smaller ones, a feed horn on three struts in front of it, motors and a counterweight behind | 9,201 / 62,591 |
| Subwoofer, `StreetShield` | One giant car speaker in a chrome basket: rolled rubber edge, cone, dust cap, magnet and cooling fins behind, spokes and a grille ring | 9,210 / 60,654 |
| Riot Screen, `RiotShield` | A solid lamp drum behind smoked riot shields | 12,194 / 65,235 |
| Radar Dome, `MilitaryShield` | A white geodesic dome with a third of its panels taken off, the flat radar antenna turns inside on its bearing | 8,910 / 55,836 |
| Rampart, `SiegeShield` | Six pointed bastions in two tiers around a slim furnace with an iron shutter | 11,995 / 29,661 |
| Warlord's Ward, `WarlordShield` | Four silk sails and six long arrows around layers of red glass | 11,988 / 58,250 |
| Mountain Heart, `ColossusShield` | A split boulder that is full of crystals inside, held by heavy iron clamps with moss-green bronze | 8,915 / 58,749 |
| Stormwall, `CataclysmShield` | The eye of a hurricane: two rings of curved steel vanes, one inside the other, around a calm empty middle with a barometer glass | 8,956 / 75,202 |
| Amber Shell, `ExtinctionShield` | The shell of an ancient turtle: thick horn plates float off a ball of amber with a coiled ammonite in it, on a spine of bone | 11,996 / 70,782 |
| Untouchable, `ForbiddenShield` | A cube in four dimensions: the inner cube is slowly becoming the outer one, held by eight black armored corners that are not joined to each other | 11,939 / 51,119 |

## EMP parts

Effects: `src/shared/RemakeEmps.luau`

| Part | Idea | Triangles |
| --- | --- | --- |
| Car Battery, `JunkEmp` | Four battered car batteries strapped around an ignition coil, thick red and black jumper cables with toothed clamps | 9,012 / 49,478 |
| Fridge Magnet, `SalvageEmp` | A scrapyard lifting magnet with a compressor and coils out of fridges; bolts, spoons, bottle caps and bright letter magnets cling to it | 9,100 / 47,627 |
| Blackout, `StreetEmp` | A street transformer: a ribbed oil tank with brown ceramic insulators to all sides, wrapped in neon sign tubes | 8,989 / 47,973 |
| Stun Baton, `RiotEmp` | The head of a giant stun baton: thick black ribbed body, yellow collar, capacitor bank behind a window, four blunt electrodes in a crown around the end | 9,204 / 47,220 |
| Jammer, `MilitaryEmp` | An army jamming station: a finned amplifier block with flat paddle and spiral antennas to all sides, coax cables, a small wave screen | 8,963 / 52,861 |
| Bell Ringer, `SiegeEmp` | A tilted gong over two big electromagnets | 8,992 / 37,079 |
| Silencer, `WarlordEmp` | A cracked ember between six dark curved blades | 9,066 / 39,761 |
| Thunderstone, `ColossusEmp` | A black boulder struck by lightning: branching glass roots of petrified lightning run through and stand out of it, gripped by a copper winding | 8,955 / 59,354 |
| Dead Air, `ExtinctionEmp` | The inside of the coldest machine: gold discs and rods of a quantum computer's cooler, frozen over, its outer shell burst into plates that float | 8,980 / 74,507 |
| Hush, `GodEmp` | An incense ball: a pierced round shell of gold and jade, open in floating pieces, with three rings inside that always keep the bowl level | 8,894 / 78,257 |
| Heat Death, `ForbiddenEmp` | The last galaxy: a tiny crimson galaxy turns in a cage of black cooling fins, and with every second one of its stars goes out | 9,085 / 42,521 |

## Blink parts

Effects: `src/shared/RemakeBlinks.luau`

| Part | Idea | Triangles |
| --- | --- | --- |
| Fuse Box, `JunkBlink` | An old fuse cabinet with its door hanging open: ceramic fuses, a big knife switch, bus bars, a nest of colored wires, half of it bypassed with a wrench | 9,216 / 53,096 |
| Slingshot, `SalvageBlink` | Thick rubber cut from truck tires is stretched from a ring of welded axles to a steel cradle in the middle, drawn back by a ratchet winch | 9,182 / 59,532 |
| Shortcut, `StreetBlink` | An open manhole that leads somewhere: cast iron ring with street pattern, cover pushed aside, rungs go down much deeper than the part | 8,993 / 60,191 |
| Breach Step, `RiotBlink` | A rescue spreader pries open a crack in space: two hydraulic jaws with toothed tips, hoses and a hand wheel | 8,971 / 48,087 |
| Quickstep, `MilitaryBlink` | Two telescoping tubes and a dark rocket motor | 9,175 / 57,637 |
| Sally Port, `SiegeBlink` | The hidden side gate of a fortress: round iron-bound tunnel mouth, a portcullis half open, winding gears and chains; the tunnel goes much deeper than the part | 8,932 / 84,348 |
| Ambush, `WarlordBlink` | A huge iron spring trap, set and open: two toothed jaws, leaf springs, chain, trigger plate in the middle | 9,199 / 56,998 |
| Seven-League Boot, `ColossusBlink` | A brown leather boot with iron toe and spur, frozen at the sole | 8,995 / 29,910 |
| Rift Jumper, `CataclysmBlink` | A torn slit in the air, held open by a broken ring of steel claws; wind goes in on one side and comes out on the other | 8,953 / 65,541 |
| Vanishing Point, `ExtinctionBlink` | A corridor of ice that never ends: frames within frames float and shrink to a point, like two mirrors facing each other | 8,845 / 54,314 |
| Pillar of Light, `GodBlink` | Column stones that float apart around a door of light | 8,987 / 47,782 |
| Elsewhere, `ForbiddenBlink` | A hole into another place: inside a cracked ball of black armor lies a night sea with an island and a lighthouse, too far away to fit | 11,983 / 62,731 |

## Legs

Eight legs of the highest grades, made the same way. Effects: `src/shared/RemakeHighLegs.luau`

| Part | Idea | Triangles |
| --- | --- | --- |
| Canyon Leaper, `ColossusReverseLeg` | A canyon of banded rock in iron straps, with a teal river that falls through it into a pool on the foot | 9,209 / 61,989 |
| Tremor Talon, `CataclysmReverseLeg` | An earthquake drum with paper and pens over a cracked, glowing shin and three rock claws | 9,573 / 71,717 |
| Raptor Leg, `ExtinctionReverseLeg` | The bones of a giant raptor in honey amber, with floating black and bronze armor | 9,041 / 74,500 |
| Angel's Leap, `GodReverseLeg` | A white recurve bow, drawn to the knee, with feathered wings at the ankle | 9,292 / 49,470 |
| Gravity's End, `ForbiddenReverseLeg` | Nothing joins thigh and shin but a black hole in the knee | 9,066 / 63,327 |
| Fossil Fuel, `ExtinctionSkateLeg` | It rolls on a cut ammonite whose chambers hold glowing amber | 9,349 / 79,379 |
| Winged Sandal, `GodSkateLeg` | A golden sandal with white wings on marble wheels, under a small temple that holds a bolt | 9,183 / 73,700 |
| Forbidden Speed, `ForbiddenSkateLeg` | So fast that it runs beside itself: see-through magenta and cyan copies slip out in front and behind | 9,409 / 74,469 |

A script can make a paint channel see-through with `CLEAR`, from 0 to 1. `ForbiddenSkateLeg` does.

## Different from the preview

- To stay within 6 meshes, some parts share a paint channel between two kinds of material. The scripts say which in `MESHES`.
- Ram plates are up to a fifth flatter than their previews, because their block is only 8 studs deep.
- The field of a shield is a few thin arcs instead of panes of hexagons.
- Only one or two pieces of a part move. The rest of the life is light, sparks and smoke.
