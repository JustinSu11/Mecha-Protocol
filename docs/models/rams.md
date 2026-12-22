# Eight ram plates, as a Robocraft blend

Claude rebuilt these on 2026-12-22 with Claude Opus 5.6, in the look that Justin chose from [this comparison](part-remakes.jpg) on 2026-12-21 ("Looks good"). They replace the eight ram plates from 2026-12-20, and keep the part ID, size, style and stats. The themes are Claude's choice.

![Before and after](rams-old-new.jpg)

**What they share:** 24 wide, 16 high, 8 deep, with the mount in the middle of the back. The carrier behind them comes from `models/kit/ram.py`. Big calm shells over black, with one strip of light or bare metal. Grades 1 to 3 have no light. Nothing moves inside the model.

| Style | What shows it |
| --- | --- |
| Plow | A plain wedge with a bow in the middle |
| Spiked | Forged spikes |
| Heavy | Solid all the way back |
| Braced | Big shock absorbers that show from the front |

**Each one has a world of its own.** Every photo is CC BY. None of the references comes from our own build code.

| Part, with its sheet | Style | Theme | Reference | Glow | Triangles | Before |
| --- | --- | --- | --- | --- | --- | --- |
| [Snowplow](rams/JunkRamPlate.jpg), `JunkRamPlate` | Plow | The front of a town's snow truck: two flared blades that meet at a bow | [Hamaton Snow Plow](https://www.flickr.com/photos/danoff/3228799404) | None | 6,614 | 8,440 |
| [Bull Bar](rams/SalvageRamPlate.jpg), `SalvageRamPlate` | Braced | The nose of a tanker truck that crossed a continent, behind thick tubes | [Milk tanker road train](https://www.flickr.com/photos/trolleway/3932419298) | None | 7,578 | 16,376 |
| [Road Grader](rams/StreetRamPlate.jpg), `StreetRamPlate` | Heavy | A road crew's grader blade that took a traffic cone along | [O&K F106 Grader](https://www.flickr.com/photos/bagalute/5075946007) | None | 4,954 | 5,652 |
| [Crowd Breaker](rams/RiotRamPlate.jpg), `RiotRamPlate` | Spiked | A roadblock on the move: steel wedges, spikes and barbed wire | [Barbed wire](https://www.flickr.com/photos/pahudson/6596293475) | Strip | 9,033 | 8,756 |
| [Mine Plow](rams/MilitaryRamPlate.jpg), `MilitaryRamPlate` | Braced | The blade of an engineer tank in desert paint | [Centurion Tank (Armoured Vehicle Royal Engineers)](https://www.flickr.com/photos/stevenimmons/3414358987) | Two strips, lamp | 9,084 | 10,410 |
| [Gate Crusher](rams/SiegeRamPlate.jpg), `SiegeRamPlate` | Heavy | A battering ram in the shape it is named after | [Bighorn sheep](https://www.flickr.com/photos/mape_s/333862119) | Strip, eyes | 8,250 | 7,270 |
| [Judgment](rams/GodRamPlate.jpg), `GodRamPlate` | Plow | A sword for a bow and a pair of scales. One pan always hangs lower | [Scales of Justice](https://www.flickr.com/photos/donkeyhotey/7468312536) | Strip, groove in the blade | 5,302 | 3,354 |
| [Continent Splitter](rams/ForbiddenRamPlate.jpg), `ForbiddenRamPlate` | Braced | An old globe, split open by the blade that sits in it, and still hot inside | [air-routes-1920 globe](https://www.flickr.com/photos/vitroids/2814230360) | Cut faces, cracks | 7,470 | 11,404 |

Together 58,285 triangles instead of 71,662.

**Counts and joints:**

- **Snowplow:** 2 blades, 6 cutting edges with 12 bolts, 1 bow, 2 marker poles, 1 light bar with 2 lamps, 1 welded patch. The blades stand on the black frame. One lamp hangs from its wire.
- **Bull Bar:** 1 hoop, 2 bars across, 2 posts, 4 shock absorbers, 1 grille of 4 slats, 2 lamps, 2 horns, 1 number plate. The hoop stands on two feet on the bumper, and the shock absorbers hold it.
- **Road Grader:** 1 blade, 2 end plates with 3 stripes each, 4 cutting edges with 12 bolts, 2 cylinders, 2 lamps, 1 cone. The blade is solid back to the carrier. The cylinders hang from the top beam.
- **Crowd Breaker:** 2 wedges, 6 spikes, 3 wires with 13 barbs each, 7 posts, 8 stripes. The posts carry two wires over the wedge, and the third is tied to it.
- **Mine Plow:** 2 shares, 10 tines, 4 shock absorbers, 1 middle post with a lamp, 1 cable in 3 clamps. The shock absorbers run from the middle post to the shares.
- **Gate Crusher:** 4 oak beams, 4 straps with 16 studs, 1 bronze head, 2 horns with 8 rings each. The straps hold the beams, and the head sits on the two in the middle.
- **Judgment:** 2 marble wedges, 1 sword, 1 beam, 2 pans on 3 chains each, 2 seals. The sword stands on the bow. The beam turns behind its guard.
- **Continent Splitter:** 2 halves, 5 pieces of land, 1 blade, 2 brass arcs, 4 shock absorbers, 4 cracks, 2 side bars. The shock absorbers push the halves apart. The blade stands on the black core.

**Where the personal effects go**, in studs from the pivot:

| Part | Place |
| --- | --- |
| Judgment | The groove in the sword glows from 5.2 down to 1.6 up, 3.9 in front. Seen from the front, the left pan hangs 9.4 from the middle at 0.3 down, and the right one 9.4 at 4.9 down, both 1.8 in front |
| Continent Splitter | The two cut faces stand 1.6 to each side of the middle, from 7.5 down to 7.3 up, and reach 2.2 in front. Four cracks run out from them |

**Checked:** `lune run models` passes them all. Every piece touches its part with and without `Detail`. Every label on the sheets points at a spot that a ray from the camera hits on that piece.

**Not done:** nobody has seen them in Studio or on a phone yet.
