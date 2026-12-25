# The 36 mortars

**Rebuilt since 2026-12-24.** [The rebuilt guns and legs](rebuilt.md) shows which ones look different now.

Claude built these on 2026-12-22, three designs in each grade. They replace the twelve blends from earlier that day. Justin approved the sample in four grades ("Yes on morters"), then all 36 in one picture. The finish is [the approved look](../references/mech-look/README.md). Size, styles and stats stay. Names, colors and sets are Claude's choice.

![All three designs of each grade](mortars-three-designs.jpg)

**What makes them mortars:** a short fat pipe that points up, with a mouth you can look into, on an open mount that shows how it is held, and finned shells you can see. The shared pieces are in `models/kit/siege.py`. The pipe leans 28 degrees to the front and ends where `src/shared/Barrel.luau` lets the shell out.

| Part, with its sheet | Style | Set | Design | Triangles |
| --- | --- | --- | --- | --- |
| [Stovepipe](mortars/JunkMortar.jpg), `JunkMortar` | Mortar | None | A trench mortar from scrap. A patched pipe stands on a round foot, two legs hold it up in front, and its shells stand beside it. | 16,222 |
| [Boiler Shot](mortars/JunkMortar2.jpg), `JunkMortar2` | Mortar | None | An old boiler with a bell mouth that rides on three big car springs. | 14,083 |
| [Drain Lobber](mortars/JunkMortar3.jpg), `JunkMortar3` | Mortar | None | A square concrete-drain pipe in a rusty sled. One jack in front pushes it up, and a shell hangs ready behind it. | 14,320 |
| [Trash Chute](mortars/SalvageMortar.jpg), `SalvageMortar` | Carpet | None | Three pipes that don't match, tied together with straps, on an A-frame of old beams. | 20,325 |
| [Organ Grinder](mortars/SalvageMortar2.jpg), `SalvageMortar2` | Carpet | None | Three pipes in one thick yoke. A big gear on the side cranks them up. | 25,893 |
| [Muffler Rack](mortars/SalvageMortar3.jpg), `SalvageMortar3` | Carpet | None | Three exhaust pipes under pierced heat covers lean in a rack, with a crate of shells behind them. | 13,117 |
| [Fence Hopper](mortars/StreetMortar.jpg), `StreetMortar` | Quick fuse | None | A slim painted pipe with a slanted clip of shells on its side. The next one slides in by itself. | 13,090 |
| [Rooftop Drum](mortars/StreetMortar2.jpg), `StreetMortar2` | Quick fuse | None | A turning drum of six shells hangs behind a slim green pipe, like a giant revolver. | 14,912 |
| [Curb Jumper](mortars/StreetMortar3.jpg), `StreetMortar3` | Quick fuse | None | A pipe between two tall shock absorbers in bright colors. The kick pushes them down. | 29,496 |
| [Checkpoint](mortars/RiotMortar.jpg), `RiotMortar` | Siege mortar | None | A giant white barrel behind a sloped riot shield with a slit. Two pistons tilt it. | 11,425 |
| [Crowd Drummer](mortars/RiotMortar2.jpg), `RiotMortar2` | Siege mortar | None | An eight-sided barrel as wide as a car on a low sled, with a shell on a loading arm. | 9,240 |
| [Kettle Drum](mortars/RiotMortar3.jpg), `RiotMortar3` | Siege mortar | None | A short wide barrel hangs in a big ring between two posts, with gas canisters around the back. | 13,188 |
| [Howitzer](mortars/MilitaryMortar.jpg), `MilitaryMortar` | Siege mortar | None | A huge short barrel tilts between two steel cheeks, two recoil cylinders lie on its back, and the next shell waits in front. | 13,574 |
| [Dug In](mortars/MilitaryMortar2.jpg), `MilitaryMortar2` | Siege mortar | None | A stubby barrel in a steel ball that turns in a round cup, with a ring of shells around it. | 14,342 |
| [Long Arm](mortars/MilitaryMortar3.jpg), `MilitaryMortar3` | Siege mortar | None | A thick barrel with a ribbed jacket on an open steel frame. Two big pistons in front lift it. | 21,401 |
| [Wall Hopper](mortars/SiegeMortar.jpg), `SiegeMortar` | Quick fuse | None | An old iron siege pipe with thick hoops in a cradle of heavy beams, with a toothed arc to tilt it. | 12,320 |
| [Belfry](mortars/SiegeMortar2.jpg), `SiegeMortar2` | Quick fuse | None | Four thin steel towers around the pipe hold two rows of shells, which drop in one after the other. | 17,800 |
| [Stone Thrower](mortars/SiegeMortar3.jpg), `SiegeMortar3` | Quick fuse | None | A flat-sided heavy barrel between two long recoil cylinders, in a low armored wedge. | 8,410 |
| [Tribute](mortars/WarlordMortar.jpg), `WarlordMortar` | Carpet | Elephant Guard | Three fat barrels side by side in one armored block, with the next three shells standing behind them. | 16,343 |
| [Three Banners](mortars/WarlordMortar2.jpg), `WarlordMortar2` | Carpet | Red Banner | Three barrels under long red blades that point at the sky. The middle one stands higher. | 13,079 |
| [Raid Bells](mortars/WarlordMortar3.jpg), `WarlordMortar3` | Carpet | Night Raid | Three black bell mouths on one round body, with a belt of shells that runs up from the floor. | 21,403 |
| [Skyfall](mortars/ColossusMortar.jpg), `ColossusMortar` | Mortar | Thunderhead | A pipe like a stone tower with four thick steps, held by four buttresses. Blue light runs in the seams. | 12,367 |
| [Magma Pipe](mortars/ColossusMortar2.jpg), `ColossusMortar2` | Mortar | Volcano | Cracked rock plates stand open around a pipe full of fire, on a low round crater. | 6,658 |
| [Titan's Grip](mortars/ColossusMortar3.jpg), `ColossusMortar3` | Mortar | Titan | Two giant steel hands close around a six-sided pipe and lift it off the ground. | 14,879 |
| [Hailfire](mortars/CataclysmMortar.jpg), `CataclysmMortar` | Quick fuse | Hurricane | Fins turn around the pipe like a storm, over a round intake full of blue light. | 17,070 |
| [Second Tremor](mortars/CataclysmMortar2.jpg), `CataclysmMortar2` | Quick fuse | Earthquake | A pile driver that shoots: a heavy ram block slides on two rails behind the pipe. | 13,333 |
| [Rift Vent](mortars/CataclysmMortar3.jpg), `CataclysmMortar3` | Quick fuse | Faultline | The armor splits into three long blades that spread at the mouth, with fire between them. | 13,554 |
| [Sky Burial](mortars/ExtinctionMortar.jpg), `ExtinctionMortar` | Mortar | Ashfall | Long bent ribs stand around a burning pipe and close above it like a cage. | 12,078 |
| [Crater Maker](mortars/ExtinctionMortar2.jpg), `ExtinctionMortar2` | Mortar | Meteor | A short fat pipe with a huge burned bell. Rough plates of rock are bolted around it. | 8,125 |
| [Old Bones](mortars/ExtinctionMortar3.jpg), `ExtinctionMortar3` | Mortar | Fossil | Three huge claws dig into the ground and hold a grooved pipe in the middle. Shells lean between them. | 15,583 |
| [Hammer of Heaven](mortars/GodMortar.jpg), `GodMortar` | Siege mortar | Sunrise | Marble rings float around a burning barrel, and four golden legs reach up to hold it. | 18,952 |
| [Sun Bell](mortars/GodMortar2.jpg), `GodMortar2` | Siege mortar | Final Judgment | A golden bell with a white rim. Twelve shells stand around it like the rays of a sun. | 24,878 |
| [The Gavel](mortars/GodMortar3.jpg), `GodMortar3` | Siege mortar | Heaven's Gate | A square white barrel, cut into blocks that float around a core of light. It rests on four gold corners. | 9,534 |
| [Rain of Ruin](mortars/ForbiddenMortar.jpg), `ForbiddenMortar` | Carpet | World's End | Three black barrels inside broken armor that floats apart, with red light where the pieces used to touch. | 13,076 |
| [Three Moons](mortars/ForbiddenMortar2.jpg), `ForbiddenMortar2` | Carpet | Event Horizon | Three barrels in the middle of two tilted rings that hang in the air around them. | 19,805 |
| [Unsaid](mortars/ForbiddenMortar3.jpg), `ForbiddenMortar3` | Carpet | Forbidden Knowledge | Three barrels in a dark frame like an open book. Thin plates fan out behind them like pages. | 8,368 |

**Checked:** `lune run models` passes all 36. Pieces only float where that is the design. While they turn, no corner reaches further than 11.5 studs from the axis.

**Not done:** nobody has seen them on a phone yet.
