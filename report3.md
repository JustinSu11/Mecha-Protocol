# Blue and red mech tags: third Studio test

PR 1249, branch `fix/no-mech-outlines` at 980dc2b, tested 2026-12-24 in a local copy, one player, test mechs placed by script. No game code was changed. All positions are in pixels from the top left of the emulated screen.

| What | Result | Numbers |
|---|---|---|
| Phone on its side: place of the row | PASS | right of the score bars, above FIRE, touches nothing |
| Touch on each picture | PASS | all three picked the right weapon, through the game's own server code |
| Tags while aiming at the top, middle and feet | PASS | none behind the pictures, score bars or match lines |
| Small aim movements, 8 s, mech at the crosshair | PASS (was 114 of 464 frames hidden) | 0 of 442 |
| Same, mech below the pictures / below the score bars | PASS | 0 of 358 / 0 of 409 while the mech's middle is below them |
| Walking mech, 12 s, at the crosshair / pictures / score bars | PASS (was 40 flips) | 0 flips, 0 hidden frames, at most 1 px beyond the mech's own step |
| Slow turn past the pictures and score bars, 10 s | PASS, see note 1 | slides, up to 14 px in one frame beyond the mech's own step |
| Other devices: the row covers no button, score bar or match line | PASS | table below |
| **Galaxy A06 and A16 with Blink: crosshair stays free** | **FAIL** | the row lies over the crosshair, see below |
| Galaxy A06 and A16 without Blink: row right of the crosshair | PASS | 67 and 66 px to the right |
| PC 1280x720 | PASS | row at the bottom, x 484, y 619, 312x87 |
| Window of 684x501 | PASS | row at the top right, x 500, y 62, 174x63, covers nothing |
| PC, close mechs with their tops above the screen | PASS, see note 2 | tags on the mechs, apart from each other |
| Output | PASS | nothing from WeaponBar, WeaponPick, MechTags or TagPlace |

## Still open: small Galaxy phones with an ability part

With Blink, the row on the A06 spans x 308 to 512 and y 108 to 171. The crosshair is at x 353, y 169.5, so the name of the first weapon lies right on it. The A16 has the same problem: row x 294 to 498, crosshair x 343. `round3-a06-with-blink.jpg`

Without Blink the row starts right of the crosshair, but it is narrower. `round3-a06-without-blink.jpg`

## The row on each device

Three weapon kinds. "FIRE" is its top left corner.

| Device | Screen | With Blink: x, y, w, h | Without Blink: x, y, w, h | FIRE |
|---|---|---|---|---|
| iPhone 17 Pro, on its side | 750x382 | 536, 62, 204, 63 | not tried | 621, 138 |
| Galaxy A06, on its side | 706x339 | 308, 108, 204, 63 | 420, 108, 162, 63 | 590, 102 |
| iPhone 7, on its side | 667x375 | 492, 62, 165, 63 | 492, 62, 165, 63 | 563, 135 |
| Galaxy A16, on its side | 686x339 | 294, 108, 204, 63 | 409, 108, 159, 63 | 576, 102 |
| iPhone 17 Pro, upright | 402x778 | 188, 189, 204, 63 | 188, 171, 204, 63 | 313, 336 |
| iPad A16, on its side | 1180x820 | 966, 62, 204, 63 | 966, 62, 204, 63 | 922, 357 |

The emulator has no iPhone SE, so the iPhone 7 stands in for the 667x375 screen. The emulator gives the A06 706x339, and the A16 686x339.

## Notes

1. The tag never flips back and forth. It slides within 24 px beside a block, so a slow turn (up to 13 degrees a second) moves it up to 17 px in one frame. A faster turn moves it more.
2. A tag goes no lower than its mech's middle. When the middle itself is behind the score bars, the tag still overlaps them. In `round3-pc-close-mechs.jpg` that happens to the enemy at the right (middle at y 58, bars at y 66 to 100). The one in the center (middle at y 122) has its tag below the bars.
3. When the row is narrower than usual, only the picked weapon shows its name. That is the case on the iPhone 7, and on both Galaxy phones without Blink. The code does this on purpose.
4. Upright phone: the Power panel still overlaps the stick (52x48 px) and Jump (44x48 px), as on `dev`.

## Limits

The match state was created by hand. The phones and the tablet were emulated. Touch was tried on the iPhone 17 Pro on its side only.
