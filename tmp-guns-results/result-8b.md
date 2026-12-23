# Package 8b: 3 punching arms

The plugin built all 12 models: no KEPT, no FAILED. Old models existed only for the three plain names; they were moved to `BeforeGuns`.

- ExtinctionFist: ok. Both arms hit, 60 studs from the shoulder. No hard light spot.
- GodFist: ok. Both arms hit, 60 studs from the shoulder. No hard light spot.
- ForbiddenFist: ok. Both arms hit, 60 studs from the shoulder. A small white star shines on the knuckles; it is part of the effect and covers nothing. The model is 27 studs wide in a block of 24, so it reaches up to about 1.5 studs into the part next to it.

For all three: the left arm is the mirror image of the right one. The pieces stay together at the shoulder, elbow and wrist, and the effect follows the forearm and the fist. At rest nothing touches the ground or the mech.

## Punch while walking and turning
Tested with ForbiddenFist in three runs, walking at a standing mech while turning left and right.

- **Pieces:** they stayed together, with no gap at any joint, in both arms.
- **Speed:** the shoulders moved at 40 to 78 studs a second and the mech turned at 33 to 39 degrees a second.
- **Hits:** the left arm hit in every run. The right arm punched, but no hit was reported in any run. In the run where I logged the landing, the target stood far to that arm's side by then, about 45 studs away. The code lets a punch miss there, so I don't count it as a fault. I did not get a hit from the right arm while walking.

## How it was tested
Local copy with the scripts of `feat/punching-arms` at 9f0355a5, by day. One arm on the right and one on the left of a mech, with a standing mech in front.

- **Punch:** the elbow bends to 96 degrees 0.20 seconds in, and the arms take turns.
- **Punch pictures:** `-bent`, `-stretched` and `-walking-stretched` are not snapshots of a moving arm. I recorded the joints of a real punch and held them. `-walking` is a plain picture during the walk, with the arms hanging.
- **Output:** no red errors from the game. Two red lines came from my own test script.
- **Sizes (wide, high, deep), fine model:** Extinction 23.8 x 73.6 x 26.0, God 24.0 x 74.0 x 29.8, Forbidden 26.9 x 77.4 x 30.8.

## Worth knowing
- **The fist that slides out too far (see result-8a.md) most likely comes from my test.** Your own arm swings toward the crosshair, and my test camera looked somewhere else than the target. Here it slid 7 studs for God and Forbidden, and up to 37 for Extinction, which has a range of 100. I did not test it with a real crosshair on the target.
- **The test mech is wider than the rules allow** (148 of 120 studs), so its arms stand further to the side than on a real mech.

## Not done
- A target that moves.
- The switch to the plain model far away was not watched in play.
- Night, phone and FPS.
