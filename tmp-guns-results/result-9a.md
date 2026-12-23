# Package 9a: 6 lower-tier punching arms

The plugin built all 12 models in 50 seconds: no KEPT, no FAILED. The old models with the six plain names were moved to `BeforeGuns` before that.

- JunkFist: ok. Both arms hit, 60 studs from the shoulder.
- SalvageFist: works, both arms hit. **One flaw: the 16 on the forearm of the left arm is mirrored and reads backwards** (`studio/SalvageFistLeft.jpg`, also visible in `play/SalvageFist.jpg`).
- StreetFist: ok. Both arms hit. Elbow: see below.
- RiotFist: ok. Both arms hit.
- MilitaryFist: ok. Both arms hit. The mirrored 05 reads as 20 on the left arm. That looks like a normal number, but the two arms of one mech show different ones. Elbow: see below.
- SiegeFist: ok. Both arms hit.

For all six: apart from the numbers, the left arm is the mirror image of the right one. The pieces stay together at the shoulder, elbow and wrist: no gap at any joint in any recorded frame of a punch. At rest nothing touches the ground or the mech.

## The bent elbows of Street and Military
Pictures: `play/StreetFist-elbow.jpg` and `play/MilitaryFist-elbow.jpg`, right arm, elbow at 96 degrees, seen from the outside.

- **StreetFist:** no plates go through each other. The mouth of one exhaust pipe comes right up to the lower edge of the upper arm, and I see no overlap. Close up, a few tiny purple and red bits at the ends of the thin cable seem to float free. A player won't notice them at fighting distance.
- **MilitaryFist:** no plates go through each other. There is a clear gap between the upper arm and the forearm.

I looked only from the outside, not from the side that faces the mech.

## How it was tested
Local copy with the scripts of `feat/punching-arms` at 796c2ef8, by day. One arm on the right and one on the left of a mech, with a standing mech in front.

- **Punch:** the elbow bends to 96 degrees, and the arms take turns.
- **`-bent`, `-stretched` and `-elbow` are not snapshots of a moving arm.** I recorded the joints of a real punch and held them. `-bent` shows the right arm, `-stretched` the left one.
- **Output:** no red errors on the server or the client.
- **Sizes (wide, high, deep):** Junk 24.0 x 75.5 x 28.7, Salvage 24.2 x 76.0 x 27.7, Street 24.0 x 76.0 x 28.2, Riot 24.0 x 75.1 x 28.2, Military 24.0 x 75.8 x 26.2, Siege 24.0 x 75.5 x 28.3. Each has 8 parts.

## Worth knowing
- **An arm disappeared in two of my camera views.** When I pointed my test camera straight at the right arm from the side, that arm was not drawn. From the same spot, aimed a little past it, it was there. I did not find the cause, and I did not see it in any other view.
- **The fist slid out 37 studs for Riot and Military, 7 for the others.** I did not look into why.
- **The test mech is wider than the rules allow** (148 of 120 studs), so its arms stand further to the side than on a real mech.

## Not done
- A target that moves, and a punch while walking.
- Night, phone and FPS.
