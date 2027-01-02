# Remade ram plates, shields, EMP and blink parts

These 45 belong to the [parts remade from the parts guide](remakes.md) and are built the same way. The ideas, models and effects are Claude's choice. Each look goes through the review that Justin asked for on 2026-12-22.

The 24 of grades 1 to 6 [look like their grade's name](#grades-1-to-6). The 21 from grade 7 up have a theme and an effect of their own:

![The 21 game models from grade 7 up, close up](remakes-defense.jpg)

A part plays its new effect only once its new model is in the place. The tables count the triangles on every mech and up close.

## Grades 1 to 6

![The 24 game models of grades 1 to 6](remakes-defense-low.jpg)

No themes and no effects: Justin decided on 2026-12-23 that these [look like their grade's name](../design/parts.md#part-grades), and approved the look on a sample of missile launchers and thrusters. Each script uses the colors and the signature pieces of its grade from `models/kit/tier_junk.py` to `tier_siege.py`. The first versions had themes, such as a microwave oven as a shield, and are gone.

A type has the same outline in all six grades, so that players know it at once. Only the material, the way of joining, the thickness and the wear change. The outlines are Claude's choice:

| Type | Outline |
| --- | --- |
| `RamPlate` | Two wide armor faces that meet in a ridge, cut upper corners, a heavy lip along the bottom, two short blunt ram studs, push struts behind |
| `Shield` | A dish of separate petals on a short neck, open away from the mech, with a blunt emitter post in the middle |
| `Emp` | Three separate coils on a thick core, the widest at the bottom, under a flat cap |
| `Blink` | A thick upright ring with an open middle, held by a clamp on each side |

Each has one model of 7,556 to 9,892 triangles in 5 meshes, for close up and for far away.

## Ram plates

Effects: `src/shared/RemakeRams.luau`

| Part | Idea | Triangles |
| --- | --- | --- |
| Avalanche, `ColossusRamPlate` | The pointed steel stem of an icebreaker between blue ice that grows past its ribs | 8,952 / 50,855 |
| Landslide, `CataclysmRamPlate` | A mass of tilted rock with a glowing seam, held by torn beams and nets | 8,986 / 48,009 |
| Meteor Plow, `ExtinctionRamPlate` | A blunt heat shield prow with 18 large black tiles and fire in the gaps | 8,986 / 49,097 |
| Judgment, `GodRamPlate` | A minting die the size of a wall: what it hits gets the verdict stamped into it. A round steel stamp with a deep relief (scales in a wreath of rays) in white and gold armor, its collar broken into floating pieces | 11,917 / 65,327 |
| Continent Splitter, `ForbiddenRamPlate` | Two small continents being driven apart by a black steel wedge: mountains with snow, coast, a dark sea that pours into the rift, tiny city lights | 8,890 / 74,098 |

## Shields

Effects: `src/shared/RemakeShields.luau`

| Part | Idea | Triangles |
| --- | --- | --- |
| Warlord's Ward, `WarlordShield` | Four silk sails and six long arrows around layers of red glass | 11,988 / 58,250 |
| Mountain Heart, `ColossusShield` | A split boulder that is full of crystals inside, held by heavy iron clamps with moss-green bronze | 8,915 / 58,749 |
| Stormwall, `CataclysmShield` | The eye of a hurricane: two rings of curved steel vanes, one inside the other, around a calm empty middle with a barometer glass | 8,956 / 75,202 |
| Amber Shell, `ExtinctionShield` | The shell of an ancient turtle: thick horn plates float off a ball of amber with a coiled ammonite in it, on a spine of bone | 11,996 / 70,782 |
| Untouchable, `ForbiddenShield` | A cube in four dimensions: the inner cube is slowly becoming the outer one, held by eight black armored corners that are not joined to each other | 11,939 / 51,119 |

## EMP parts

Effects: `src/shared/RemakeEmps.luau`

| Part | Idea | Triangles |
| --- | --- | --- |
| Silencer, `WarlordEmp` | A cracked ember between six dark curved blades | 9,066 / 39,761 |
| Thunderstone, `ColossusEmp` | A black boulder struck by lightning: branching glass roots of petrified lightning run through and stand out of it, gripped by a copper winding | 8,955 / 59,354 |
| Dead Air, `ExtinctionEmp` | The inside of the coldest machine: gold discs and rods of a quantum computer's cooler, frozen over, its outer shell burst into plates that float | 8,980 / 74,507 |
| Hush, `GodEmp` | An incense ball: a pierced round shell of gold and jade, open in floating pieces, with three rings inside that always keep the bowl level | 8,894 / 78,257 |
| Heat Death, `ForbiddenEmp` | The last galaxy: a tiny crimson galaxy turns in a cage of black cooling fins, and with every second one of its stars goes out | 9,085 / 42,521 |

## Blink parts

Effects: `src/shared/RemakeBlinks.luau`

| Part | Idea | Triangles |
| --- | --- | --- |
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
