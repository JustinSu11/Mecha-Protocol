# Blue and red mech tags: second Studio test

PR 1249, branch `fix/no-mech-outlines` at 13efc07, tested 2026-12-24 in a local copy, one player, test mechs placed by script. No game code was changed.

| What | Result | Numbers |
|---|---|---|
| Below the feet, 0.5 to 1.9 degrees | PASS (was 13 of 36) | 36 of 36, from two places |
| Above the top, 0.5, 1 and 1.9 degrees | PASS | all spotted, 2.5 not |
| 2.5 degrees below | PASS | 0 of 9 at 2.5 degrees from the mech's box, see note 1 |
| Thin post, crosshair on the beam | PASS (was a miss) | spotted at about 600, 900 and 1,300 studs, 52 to 76% of the mech visible |
| Behind a hill | PASS | 0 of 10 spotted |
| Behind a wall bigger than the mech | PASS | 0 of 10 spotted, 5 s wait |
| Phone on its side, crosshair on the mech's middle or above | PASS | tags 4 px below the row, readable, never beside the mech |
| Phone on its side, crosshair lower on the mech | **FAIL** | the tag goes back behind the weapon pictures, see below |
| Phone on its side, turning the camera | **FAIL at that limit** | see below |
| PC 1280x720, tag height | PASS | 3 to 5 px above the top, for one red and two blue tags |
| PC, mech close by with its top above the screen | PASS, see note 2 | tag at y 4 to 47, on the mech and clear of the match lines (y 66 to 100) |
| PC, three mechs lined up | PASS | 2 px gaps, no overlap |
| Weapon pictures, keys 1, 2, 3 | PASS | all three show, and the keys ask for the right weapon. The test mode has no server side for the pick, so the switch itself was not tested |
| Output | PASS | nothing from MechTags, Spotters, Spot, TagPlace or Spotting |

## Still open: phone on its side

The tag goes below the row only while the mech's middle is lower than about y 187 on a 382 px high screen. The crosshair is at y 191. So as soon as the player aims slightly below the mech's middle, the tag jumps back up behind the pictures, even with the crosshair on the mech. `round2-phone-still-covered.jpg`

- **Small aim movements (6 degrees sideways, 2 up and down, 8 s):** the enemy's tag was behind the row in 114 of 464 frames.
- **A walking mech at that limit, camera held at one height:** the tag flipped between the two places **40 times in 12 s**. The bob of its walk (5 px on the screen) is enough.
- **Slow turn left to right, 10 s:** one jump per tag when it meets or leaves the row, as expected. No flicker.
- **Slow turn up and down, 10 s:** two big jumps per tag.
- **Largest step in one frame:** 79 px. Away from the row, 4 px or less.

Cause: the last line of `TagPlace.over` returns to the old place when the new one is lower than the mech's middle.

Possible fix: move the row of weapon pictures out of the middle on a phone, as in the design frame (top right). Then the tags don't have to move. If the row stays, let the tag go lower than the middle, and only switch back after a clear margin.

## Notes

1. Measured from the middle of the mech's base, 2.5 degrees was still spotted (7 of 9 and 9 of 9). The near edge of the mech is closer to the crosshair than that point, so the real angle was 1.87 to 1.95 degrees in the second set. That follows the 2 degree rule. In the first test the angles were measured the same way.
2. The tag sits above the match lines there, not below them, because it fits between them and the edge of the screen.
3. When a tag goes below the row it covers the lower half of its own mech, close to the crosshair.
4. Upright phone: the Power panel overlaps the stick and Jump on `dev` too. This branch doesn't change that code. Read from the code, not run.

## Limits

The match state and the weapon remote were created by hand. The phone was emulated. The 36 looks were sent straight to the server. The pictures of the feet and the post were made with the real Q key.

Pictures: `round2-below-the-feet.jpg`, `round2-thin-post.jpg`, `round2-phone-on-its-side.jpg`, `round2-phone-still-covered.jpg`, `round2-pc-blue-and-red.jpg`
