# Blue and red mech tags: fourth Studio test

PR 1249, branch `fix/no-mech-outlines` at b935694, tested 2026-12-24 in a local copy, one player, test mechs placed by script. No game code was changed. Positions are in pixels from the top left of the emulated screen.

| What | Result | Numbers |
|---|---|---|
| Galaxy A06 and A16 on their side with Blink: 2, 3 and 5 kinds | PASS | the row covers no crosshair, arcs, match lines, scores, button or stick, table below |
| Tap on a picture at the left, A06 | PASS | all three pick their weapon, the mech and the camera don't move, also when held for 1 s |
| **Finger slides on a picture at the left, A06** | **FAIL** | the stick starts and the mech walks, see below |
| Stick below the row | PASS | steers as usual, up and to the right |
| Tap a picture while another finger holds the stick | PASS | picks the weapon, and the mech keeps walking |
| Outside a match, A06 and A16, 3 kinds | PASS | row at 62, 143, 204x63: clear of Leave, the menu button and the text at the top |
| Tags, mech at the crosshair | PASS | 0 of 322 frames behind the pictures or scores, no jumps |
| Tags, mech below the row at the left | PASS | 0 of 186 frames behind, no jumps |
| iPhone 17 Pro on its side | PASS | row at the top right as before: 536, 62, 204x63 |
| PC 1280x720 | PASS | row at the bottom as before: 484, 619, 312x87 |
| Output | PASS | nothing from WeaponBar, WeaponPick, MechTags, TagPlace or Pilot |

## Still open: sliding on a picture

The pictures at the left lie inside the area of Roblox's moving stick. A clean tap is fine. When the finger moves while it is on a picture, the stick appears under it:

- **6 px wobble during a short tap:** the weapon is picked, but the mech also takes a small step (1.5 studs).
- **30 px slide up, about 1 s:** no weapon is picked, and the mech walks 71 studs.
- **30 px slide to the right:** the weapon is picked, and the mech walks 71 studs.

On the iPhone 17 Pro, where the row is at the top right, a 30 px slide down moves nothing.

The pictures should keep the whole touch, from the first contact until the finger lifts. I did not look for the cause in the code.

## The row on the small phones, with Blink

| Kinds | Galaxy A06 (706x339): x, y, w, h | Galaxy A16 (686x339): x, y, w, h | Where |
|---|---|---|---|
| 2 | 420, 108, 92, 59 | 410, 108, 88, 57 | right of the crosshair |
| 3 | 24, 140, 204, 63 | 24, 140, 204, 63 | left, below the match lines |
| 5 | 24, 140, 260, 63 | 24, 140, 250, 63 | left, below the match lines |

On the A06 the crosshair is at 353, 169.5, and its arcs and percent reach from about x 303 to 419.

## Notes

- In a match, the last match line ("Blink ready") sits right above the first pictures, with a few pixels between them.
- Outside a match the row starts right where the Leave button ends (y 143). They don't overlap, but they touch.

## Limits

The match state was created by hand. The phones were emulated, and the touches were sent by script. "Outside a match" means the mech without its match mark in the test mode, not a real visit to the practice arena.
