# Eight shields, as a Robocraft blend

Claude rebuilt these on 2026-12-22 with Claude Opus 5.6, in the look that Justin chose from [this comparison](part-remakes.jpg) on 2026-12-21 ("Looks good"). They replace the eight shields from 2026-12-20, and keep the part ID, size, style and stats. The themes are Claude's choice.

![Before and after](shields-old-new.jpg)

**What they share:** 14 x 14 x 14, with the mount in the middle of the bottom, and they look to the front. The foot below them comes from `models/kit/dish.py`. Big calm shells over black, with one strip of light or bare metal. Grades 1 to 3 have no light. Nothing moves inside the model.

| Style | What shows it |
| --- | --- |
| Shield | One emitter on a base |
| Big | A wide wall or dish |
| Light | A small, open emitter |
| Second wind | A second emitter, folded away |

**Each one has a world of its own.** Every photo is CC BY. None of the references comes from our own build code.

| Part, with its sheet | Style | Theme | Reference | Glow | Triangles | Before |
| --- | --- | --- | --- | --- | --- | --- |
| [Microwave](shields/JunkShield.jpg), `JunkShield` | Shield | A burnt kitchen microwave that still hums, with its glass plate as the antenna | [Microwave](https://www.flickr.com/photos/54131547@N00/11706671064) | None | 4,692 | 7,390 |
| [Satellite Dish](shields/SalvageShield.jpg), `SalvageShield` | Light | A dish from a roof. One leaf is gone, and a tin can does the listening | [Satellite dish](https://www.flickr.com/photos/ryaninc/472916273) | None | 8,066 | 7,834 |
| [Subwoofer](shields/StreetShield.jpg), `StreetShield` | Second wind | A boom box as wide as the block. The second speaker is folded onto its back | [Ghetto Blaster](https://www.flickr.com/photos/httpwwwflickrcomphotostopend/1384823557) | None | 6,974 | 7,628 |
| [Riot Screen](shields/RiotShield.jpg), `RiotShield` | Big | Five riot shields stand shoulder to shoulder, with the checkered band of a riot squad | [NSW Police Force Public Order And Riot Squad](https://www.flickr.com/photos/special-fx/6126335815) | Slots, emitter | 5,498 | 9,832 |
| [Radar Dome](shields/MilitaryShield.jpg), `MilitaryShield` | Light | A white radar ball on its tower, with one panel off | [BOM Weather Radar at Berrimah 2002](https://www.flickr.com/photos/40132991@N07/4496055026) | Strip, open panel | 6,252 | 5,328 |
| [Rampart](shields/SiegeShield.jpg), `SiegeShield` | Big | A tortoise that stands up and shows its shell, and the seams glow like coals | [Greek tortoise](https://www.flickr.com/photos/quinet/8435299560) | Seams | 6,874 | 8,750 |
| [Sanctuary](shields/GodShield.jpg), `GodShield` | Shield | A round gate stands open around a small sun, and two gold rings float over it. In the picture, the approved preview is on the left and the game model on the right | [Heaven's Gate, approved by Justin](../references/new-parts/README.md) | Sun, gaps of the gate | 34,941 | 8,586 |
| [Untouchable](shields/ForbiddenShield.jpg), `ForbiddenShield` | Light | A jellyfish drifts over its own foot. Nobody touches its arms twice | [jellyfish](https://www.flickr.com/photos/stacyblackman/4226091446) | Two rings, heart, drops | 18,154 | 8,812 |

Together 67,212 triangles instead of 64,160.

**Counts and joints:**

- **Microwave:** 1 case, 1 tray, 1 door with a burnt hole, 1 handle, 1 panel with 9 buttons and 1 knob, 1 glass plate on 3 wires, 1 cord. The case hangs over the black core. The plate stands on the roof.
- **Satellite Dish:** 5 leaves, 6 ribs, 1 rim, 1 bent wire, 1 tin can on 3 legs, 1 head on 2 arms, 1 cable. The dish sits on the head, and the head on the black pedestal.
- **Subwoofer:** 2 speakers with 8 screws each, 1 cassette deck, 1 dial, 3 knobs, 6 keys, 1 handle, 1 antenna, 1 sticker. The second speaker hangs on two hinges.
- **Riot Screen:** 5 shields with 1 slot each, 1 checkered band, 1 baton, 2 grips, 1 emitter. The shields stand on two curved rails behind them.
- **Radar Dome:** 23 panels, 2 caps, 1 open panel with an antenna, 1 collar, 1 ladder with 9 rungs, 2 boxes. The panels lie on a black ball, and the ball sits in the collar.
- **Rampart:** 13 horn plates, 18 battlements, 1 head, 4 legs with 3 claws each. The horn plates stand on the glowing layer. The belly stands on the pedestal.
- **Sanctuary:** 8 leaves with 8 gold wedges between them, 1 foot with rivets, 1 sun, 2 loose rings. The leaves stand on the foot. The rings touch nothing on purpose, because they float.
- **Untouchable:** 1 bell with 16 stripes, 1 heart in 8 ribs, 4 arms, 12 threads with 1 drop each. The bell and the arms hang on the trunk. The threads hang from the rim.

**Where the personal effects go**, in studs from the pivot:

| Part | Place |
| --- | --- |
| Sanctuary | The sun sits in the middle of the gate. The big ring floats 1.7 down and has a radius of about 5.4, the small one 0.9 down with about 3 |
| Untouchable | The bell is 12.7 wide and goes from 1.9 to 6.9 up. The heart sits 3.2 up in its middle and has a radius of 1.9. The ring under the rim is 1.75 up |

**Checked:** `lune run models` passes them all. Every piece touches its part with and without `Detail`. Every label on the sheets points at a spot that a ray from the camera hits on that piece.

**Not done:** nobody has seen them in Studio or on a phone yet.
