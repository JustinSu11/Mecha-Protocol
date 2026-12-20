# Eight blinks

Claude made these on 2026-12-20 for D70 of the [handoff](../HANDOFF.md), from the shared kit. Nobody has seen them in Studio. The spec is in words, because Claude can't make reference images here. The shapes and the exact glow colors are Claude's choice.

**Size:** 14 wide, 14 high and 14 deep, with the pivot in the middle and the pad on the bottom, like the shields. The foot is flat and has eight sides, so that a blink and a shield differ even from behind.

A blink is a place to go through. Its middle is open or empty, and nothing on it points at a target:

| Style | What shows it |
| --- | --- |
| Plain | A standing ring of ten coils. You can look through it from the front |
| Long jump | A stack of five thick windings |
| Quick charge | A small standing ring between two blocks of seven cooling fins |
| Armored | Two rings of coils that lie above each other in a cage of four posts |

**Shared meshes:** the two of one style have the same `Secondary` and the same `Hardware`. `models/kit/blink.py` has the foot and the four styles.

| Part | Style | What tells it apart | Glow | Triangles | Without `Detail` |
| --- | --- | --- | --- | --- | --- |
| Quickstep, `MilitaryBlink` | Quick charge | Arrows up the fins, a stopwatch under the ring and the spikes of a running shoe | The hand of the stopwatch | 16,862 | 14,570 |
| Sally Port, `SiegeBlink` | Armored | A gatehouse: four towers with battlements, a portcullis on two sides that is half up, barred shutters on the other two | Four lamps at the gates | 25,078 | 21,668 |
| Ambush, `WarlordBlink` | Plain | Tall grass made of blades around the ring, and a hood over it | Two narrow eyes in the hood, front and back, amber | 16,332 | 15,644 |
| Seven-League Boot, `ColossusBlink` | Long jump | Cast blocks that get wider to the ground, a toe cap, a heel with a spur, and straps with buckles | The print of a boot in the top plate, turquoise | 7,929 | 6,639 |
| Rift Jumper, `CataclysmBlink` | Long jump | A casing that is torn open all the way around, with claws that hold the halves | The rift between the teeth, magenta | 8,808 | 8,808 |
| Vanishing Point, `ExtinctionBlink` | Plain | Square frames that shrink toward the ring from the front and the back, tied with ribs | 16 lines on each side that run to the empty middle, dull silver | 17,552 | 17,552 |
| Pillar of Light, `GodBlink` | Armored | A small temple with four fluted columns, steps and a roof of rays | A shaft of warm light through the middle and the hole in the roof | 24,630 | 23,942 |
| Elsewhere, `ForbiddenBlink` | Quick charge | A pointed doorway around the ring with its door left ajar, and fingers on the frame. The same on the back | A pale sky in the ring, with hills, a dead tree and a tower in front of it | 17,364 | 17,364 |

**Where the personal effects go**, in studs from the pivot (right, up, front):

| Part | Place |
| --- | --- |
| Ambush | The eyes at (±1.7, 5.4, 2.1), and the same behind |
| Seven-League Boot | The print at (0, 6.6, 0), 8 studs long, with the toes to the front |
| Rift Jumper | Around the stack, with a radius of 4.75, between 1.4 studs below the middle and 2.6 above it |
| Vanishing Point | The lines meet at (0, 1.2, 0). They end 2.5 studs from it |
| Pillar of Light | From (0, −4.6, 0) to (0, 6.9, 0), with a radius of 0.55. The cage leaves room for 3 studs |
| Elsewhere | The sky at (0, 0.8, 0), with a radius of 1.6, facing the front and the back |

**Checked by machine:** the build script, for the size, the meshes and loose pieces.

**Not checked:** `lune run models`, and how they look in Studio.

![The eight blinks from the front right](blinks-quarter.jpg)

![The eight blinks from the left](blinks-left.jpg)

![The eight blinks from the front](blinks-front.jpg)

![The eight blinks from the back](blinks-back.jpg)

**The line-up:** [six of them and two shields in the same gray](blinks-lineup.jpg), in a mixed order. The [key](blinks-lineup-key.md) is in its own file.
