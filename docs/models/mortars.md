# The twelve mortars

Claude made these on 2026-12-20 for D59 and D70 of the [handoff](../HANDOFF.md), from the shared kit. Nobody has seen them in Studio. The spec is in words, because Claude can't make reference images here. The shapes and the exact glow colors are Claude's choice.

**All twelve:** 16 wide, 20 high, 20 deep, with the pivot in the middle and the mount on the bottom. The pipe leans 28° to the front and ends where `src/shared/Barrel.luau` lets the shell out. The pipe hangs between two towers with a bolted clutch on both sides. Nothing moves inside the model.

| Style | What shows it | Middle of the mouth (right, front, up) | Bore |
| --- | --- | --- | --- |
| Plain | One pipe on two braces | 0, 4.45, 7.55 | 5.2 |
| Siege | A huge bore, recoil cylinders on its back and four heavy feet | 0, 3.95, 6.6 | 8.0 |
| Quick fuse | A slim pipe with cooling rings, and four finned shells behind it | 0, 5.25, 8 | 4.3 |
| Carpet | Three thin pipes in two frames, 3.5 studs apart | 0 and ±3.5, 5.6, 8.55 | 2.7 each |

**Shared meshes:** the mortars of one style have the same `Hardware`, and their `Secondary` is the same too. So the twelve need 52 different meshes instead of 69, and six of the 52 are personal lights. `base()` in `models/kit/mortar.py` makes the shared part, so don't add anything else to those two channels.

| Part | Style | What tells it apart | Glow | Triangles | Without `Detail` |
| --- | --- | --- | --- | --- | --- |
| Stovepipe, `JunkMortar` | Plain | Stove pipe in sheets that don't match, with a torn rim, a stove in front and a flue at the back | None | 19,264 | 10,982 |
| Trash Chute, `SalvageMortar` | Carpet | Three pipes in a dumpster with its lid thrown open, held up by two lifting arms | None | 15,823 | 8,523 |
| Fence Hopper, `StreetMortar` | Quick fuse | A pogo spring around the pipe, behind a picket fence | None | 22,186 | 16,918 |
| Checkpoint, `RiotMortar` | Siege | Three riot shields and a striped barrier arm in front of a huge bore | Two lights behind bars at the back | 14,376 | 9,388 |
| Howitzer, `MilitaryMortar` | Siege | Armor in steps around the bore, spades at the front and four shells in a rack | Two small lamps behind bars | 17,560 | 10,190 |
| Wall Hopper, `SiegeMortar` | Quick fuse | A scaling ladder with hooks up the pipe, behind a ram of two plates | A small light behind bars on each side | 18,270 | 11,860 |
| Tribute, `WarlordMortar` | Carpet | A crown on each of three pipes, and a war horn at each corner | The coins that are melted into the base, gold | 23,650 | 17,704 |
| Skyfall, `ColossusMortar` | Plain | A rim of cast blocks like a well, and buttresses like cliffs | Daylight at the bottom of the bore, up to the rim, sky blue | 14,485 | 8,473 |
| Hailfire, `CataclysmMortar` | Quick fuse | A cage of bent bars around the pipe, and torn roof plates on the base | Burning hailstones in the cage and on the base, orange | 29,458 | 23,024 |
| Sky Burial, `ExtinctionMortar` | Plain | Vertebrae and ribs around the pipe, claws at the corners and a bird's skull in front | A ring of feathers around the mouth, pale violet | 25,028 | 19,650 |
| Hammer of Heaven, `GodMortar` | Siege | A rim of leaves, columns, an anvil in front and a hammer cocked behind the mouth | The anvil mark, and a star on both faces of the hammer, white | 18,322 | 14,018 |
| Rain of Ruin, `ForbiddenMortar` | Carpet | Three pipes between slate blades, with slabs like gravestones around them | Thin lines that run down the pipes, and a crack in the base, red | 21,402 | 14,268 |

**Where the personal effects go**, in studs from the pivot (right, front, up):

| Part | Place |
| --- | --- |
| Tribute | The three mouths, and the coins at (0, ±7, −6.5) |
| Skyfall | The bottom of the well at (0, 2.5, 3.9), 4.6 wide, facing along the pipe |
| Hailfire | The middle of the cage at (0, 3.7, 5.1), with a radius of 3 |
| Sky Burial | The middle of the ring at (0, 4, 6.7), with a radius of 4.3 |
| Hammer of Heaven | The anvil mark at (0, 7.2, −6), and the middle of the hammer's head at (0, −7.9, 6.9) |
| Rain of Ruin | Down each pipe from the mouth for 9 studs, and the crack at (0, ±7, −6.7) |

**Checked by machine:**

- The build script: the size, the meshes and loose pieces.
- 111 to 113 rays for each mortar, along the path of the shell, from 6.2 studs inside the pipe to 38 studs past the mouth. They cover a circle 4.2 studs wide, or 2.5 in each pipe of the Carpet style. Nothing is in the way. The first version had metal across the bore on five of them, which no picture showed. In Skyfall the rays start 4 studs inside, right above the sky, because a shell reaches that deep at the start.

**Not checked:** `lune run models`, and how they look in Studio.

![All twelve from the front right](mortars-quarter.jpg)

![All twelve from the left](mortars-left.jpg)

![All twelve from the front](mortars-front.jpg)

![All twelve from the back](mortars-back.jpg)

**The line-up:** [eight guns in the same gray](mortars-lineup.jpg), in a mixed order. The [key](mortars-lineup-key.md) is in its own file.
