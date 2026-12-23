# Package 8a: 3 punching arms

The plugin built all 12 models: no KEPT, no FAILED. Old models existed only for the three plain names; they were moved to `BeforeGuns`.

- WarlordFist: ok. 12 punches, both arms, and one block of the target broke off. One glossy green shoulder plate at a time turns white in the sun. Which plate it is changes with the angle, so it is a reflection and not a lamp.
- ColossusFist: ok. Both arms hit. No hard light spot.
- CataclysmFist: ok. Both arms hit. No hard light spot. It is 26 studs wide in a block of 24, so its floating rocks reach about 1 stud into the part next to it.

For all three: the left arm is the mirror image of the right one. The pieces stay together at the shoulder, elbow and wrist, and the glow follows the forearm and the fist. Nothing touches the ground.

## How it was tested
Local copy with the scripts of `feat/punching-arms` at e9d36cde plus the dark band of `fix/storm-drum-dark`, by day. One arm on the right and one on the left of a standing mech, with a standing mech in front.

- **Punch:** the elbow bends to 96 degrees 0.20 seconds in, and the arms take turns.
- **Hits:** for Colossus and Cataclysm the server reported a hit from each side, 60 studs from the shoulder.
- **Punch pictures:** `-bent` and `-stretched` are not snapshots of a moving arm. I recorded the joints of a real punch and held them at 0.18 to 0.19 and 0.38 seconds.
- **Output:** no red errors from the game. The only red lines came from my own camera script while no mech was there.
- **Sizes (wide, high, deep), fine model:** Warlord 24.0 x 75.7 x 30.0, Colossus 23.8 x 75.6 x 29.9, Cataclysm 26.0 x 74.3 x 30.7.

## Worth knowing
- **The fist can go too far for a moment.** Around the hit it slid out up to 7 studs on its rod, as if the target were 70 studs away and not 60. It lasted under a tenth of a second, until the server's hit arrived. My test aimed at a spot inside the target. A player's aim should stop at its surface, so this may never show in a real fight.
- **The test mech is wider than the rules allow** (148 of 120 studs). The arms need that room on this simple body, and the test build is not checked.

## Not done
- Punching while walking or turning, and at a target that moves or stands to the side.
- The switch to the plain model far away was not watched in play.
- Night, phone and FPS.
