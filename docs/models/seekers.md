# Eight seekers

Claude made these on 2026-12-20 for D70 of the [handoff](../HANDOFF.md), from the shared kit. Nobody has seen them in Studio. The spec is in words, because Claude can't make reference images here. The shapes and the exact glow colors are Claude's choice.

**Size:** 8 wide, 8 high and 20 deep, with the pivot in the middle. The bearing is on the left, where the gun mounts, and the bolted clutch is on the right. The barrel lies on the middle line and ends 10 studs in front of the pivot, so the `Muzzle` stays in the middle of the front.

| Style | What shows it |
| --- | --- |
| Plain | One barrel, and a hooded eye on an arm beside it. The eye is at (2.55, 2.45) and looks to the front |
| Wide eye | A round lens as big as the gun, with the barrel through its middle like a pupil |
| Swarm | A honeycomb of 19 small muzzles. The middle one is the `Muzzle` |
| Long leash | A long thin barrel under an antenna with four rods |

**Shared meshes:** the two guns of one style have the same `Secondary` and the same `Hardware`. So the eight have 48 meshes, of which 40 are different. Eight of those are lights, and six of the eight are personal. `models/kit/small.py` has the bearing, the clutch and the frame for everything that is 8 x 8 x 20, and `models/kit/seeker.py` has the four styles.

| Part | Style | What tells it apart | Glow | Triangles | Without `Detail` |
| --- | --- | --- | --- | --- | --- |
| Falconer, `SiegeSeeker` | Wide eye | A falcon's hood of five curved plates over the eye, with a crest, a beak and talons that grip the frame | A lamp behind bars | 12,814 | 8,332 |
| Wolfpack, `MilitarySeeker` | Swarm | The muzzles are between the jaws of a wolf. Drums of rounds sit at the breech | The two eyes of the wolf, behind bars | 13,054 | 8,300 |
| Bounty Hunter, `WarlordSeeker` | Plain | A wanted poster with a skull on both sides of the breech, a belt of rounds, a hat brim over the eye and a pair of cuffs | The burning edge of the poster, orange | 11,046 | 8,304 |
| Long Shadow, `ColossusSeeker` | Long leash | Cast blocks with a sundial, and a long blade under the barrel | The edge of the blade and a streak on both sides of it, amber | 9,572 | 6,898 |
| Plague of Locusts, `CataclysmSeeker` | Wide eye | A locust: folded wings on the roof, jumping legs with thorns on the sides, jaws and feelers | 39 facets of the eye, yellow-green | 11,314 | 9,352 |
| Carrion Swarm, `ExtinctionSeeker` | Swarm | A spine and bare ribs around the breech, with scraps of hide, and bone fingers that hold the nest | 11 of the 19 cells, rust red. The middle one is dark | 13,026 | 10,448 |
| Fathom, `GodSeeker` | Long leash | A brass diving helmet on the back: porthole faceplate, side ports, bolted corselet and an air hose. Worn: chipped plates, a welded patch, bare actuators under the barrel | The porthole and the three ports, sea teal | 12,044 | 7,500 |
| Fate, `ForbiddenSeeker` | Plain | A die in a socket of bone fingers, a thread that winds from its spool around the barrel, and open shears | The pips of the die, violet | 11,544 | 8,000 |

**Where the personal effects go**, in studs from the pivot (right, up, front):

| Part | Place |
| --- | --- |
| Bounty Hunter | The middle of each poster at (±2.8, 0, −6.5), 3.6 wide and 5.8 high, facing out |
| Long Shadow | The streaks run from (±0.5, −1.2, 4.9) to (±0.5, −1.0, 9.2) |
| Plague of Locusts | The middle of the eye at (0, 0, 7.2), with a radius of 2.6 |
| Carrion Swarm | The cells end at 9.65 in front, and lie within 3.7 studs of the middle |
| Fathom | The porthole at (0, 0.9, −3.6), facing front, with a radius of 0.9. The side ports at (±2.6, 1.1, −5.9), facing out, and the top port at (0, 3.8, −5.9) |
| Fate | The middle of the die at (0, 1.75, −6.2). It is 3.2 studs wide. Its pips are one mesh and its body is in `Accent`, so a rolling die has to be an effect on top |

**Checked by machine:** the build script, for the size, the meshes and loose pieces. 81 rays from inside each middle barrel to 60 studs past it: nothing is in the way, and each bore is open for at least 2.3 studs.

**Not checked:** `lune run models`, and how they look in Studio.

![The eight seekers from the front right](seekers-quarter.jpg)

![The eight seekers from the left](seekers-left.jpg)

![The eight seekers from the front](seekers-front.jpg)

![The eight seekers from the back](seekers-back.jpg)

**The line-up:** [six of them, a railgun and a scattergun in the same gray](seekers-lineup.jpg), in a mixed order. The [key](seekers-lineup-key.md) is in its own file.
