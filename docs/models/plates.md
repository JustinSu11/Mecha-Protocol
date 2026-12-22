# Seven plates, as a Robocraft blend

Claude rebuilt these on 2026-12-22 with Claude Opus 5.6, in the look that Justin chose from [this comparison](part-remakes.jpg) on 2026-12-21 ("Looks good"). They replace the seven plates from 2026-12-20, and keep the part ID, size, style and stats. The themes are Claude's choice. The eighth plate, Crowd Shield, was the [sample](RiotPlate-blend.jpg) for this look.

![Before and after](plates-old-new.jpg)

**What they share:** 20 wide, 20 high, 4 deep, with the mount in the middle of the back. The bracket behind them comes from `models/kit/panel.py`, and the black backing in front of it from `models/kit/armor.py`. Big calm shells over black, with one strip of light or bare metal. Grades 1 to 3 have no light. Nothing moves inside the model.

| Style | What shows it |
| --- | --- |
| Plate | One layer |
| Thick | Stacked layers, the last one in front of a light |
| Light | A sheet with holes or an open window |
| Cloaked | Small tiles with gaps |

**Each one has a world of its own.** Every photo is CC BY. None of the references comes from our own build code.

| Part, with its sheet | Style | Theme | Reference | Glow | Triangles | Before |
| --- | --- | --- | --- | --- | --- | --- |
| [Road Sign](plates/JunkPlate.jpg), `JunkPlate` | Plate | A stop sign as big as a door that somebody ran over, with the street name still bolted across it | [Old Stop Sign](https://www.flickr.com/photos/theonlyanla/2421947098) | None | 2,690 | 4,018 |
| [Car Door](plates/SalvagePlate.jpg), `SalvagePlate` | Light | The door of a family car, in somebody else's blue | [Car Door](https://www.flickr.com/photos/114264438@N03/14280552485) | None | 2,305 | 5,242 |
| [Garage Door](plates/StreetPlate.jpg), `StreetPlate` | Cloaked | A garage door that was painted over at night. A car backed into one corner | [Wrecked Garage Door](https://www.flickr.com/photos/professorcooper/534137756) | None | 4,724 | 6,320 |
| [Field Plate](plates/MilitaryPlate.jpg), `MilitaryPlate` | Light | The nose of a wartime jeep, slots, lamps, rope and all | [Jeep (WW2)](https://www.flickr.com/photos/terry_wha/37169020) | Strip, lamps | 4,320 | 4,756 |
| [Blast Door](plates/SiegePlate.jpg), `SiegePlate` | Thick | A castle gate in four layers: stone, torchlight, oak and iron | [Wooden church door/gate](https://www.flickr.com/photos/qubodup/3191806739) | Light between the boards | 4,110 | 5,574 |
| [Aegis](plates/GodPlate.jpg), `GodPlate` | Plate | A round shield of white and gold, with a face that turns whoever looks at it to stone | [Athena's shield (2)](https://www.flickr.com/photos/75001512@N00/4395051732) | Ring, eyes | 11,418 | 6,235 |
| [Event Horizon](plates/ForbiddenPlate.jpg), `ForbiddenPlate` | Cloaked | The sun during an eclipse, and black tiles drift around it | ["Golden ring" Solar eclipse](https://www.flickr.com/photos/yoozigen/7237199134) | Ring, bead, cracks | 3,294 | 5,056 |

Together 32,861 triangles instead of 37,201.

**Counts and joints:**

- **Road Sign:** 1 sign with a white rim, 1 raised hand, 1 torn corner, 1 street name with 6 bars, 3 bullet holes. The sign lies on the black backing. The street name crosses it on two bolts.
- **Car Door:** 1 door panel, 1 window frame, 1 broken pane, 1 chrome strip, 1 handle, 1 mirror, 5 spots of rust and primer, 2 hinges. The panel and the frame lie on the black backing. The mirror sits on the window frame.
- **Garage Door:** 16 panels, 2 rails with 5 slots each, 1 sprayed crown with 4 drips, 1 handle, 1 lock. Every panel stands on the black backing with a gap around it.
- **Field Plate:** 1 sheet with 10 bars and 9 slots, 2 big lamps, 2 small lamps, 1 bumper, 1 rope with 6 turns, 1 disc, 2 latches. The sheet, the hood edge and the bumper lie on the black backing.
- **Blast Door:** 13 stones, 6 oak boards, 1 portcullis of 4 bars and 3 straps with 12 studs, 2 chains of 4 links. The portcullis lies on the boards, and the boards stand in front of the light.
- **Aegis:** 1 round shield, 1 golden rim, 14 snakes, 1 face with 2 eyes, 4 corners. The face and the snakes lie on the shield. The corners sit on the black backing.
- **Event Horizon:** 1 black disc, 1 ring of fire with 1 bead, 12 inner tiles, 16 outer tiles, 7 cracks. Every tile stands on the black backing, at one of four heights.

**Where the personal effects go**, in studs from the pivot:

| Part | Place |
| --- | --- |
| Aegis | The ring of light is 8.2 from the middle and 1 in front. The eyes are 1.3 to each side, 0.4 up and 1.8 in front |
| Event Horizon | The ring has its middle at the pivot, 0.9 in front, with a radius of 4.9. The black disc inside has a radius of 4.6. The bead sits up and to the right, 4.95 from the middle |

**Checked:** `lune run models` passes them all. Every piece touches its part with and without `Detail`. Every label on the sheets points at a spot that a ray from the camera hits on that piece.

**Not done:** nobody has seen them in Studio or on a phone yet.
