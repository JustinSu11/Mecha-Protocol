# New screens: third Studio test (stopped early)

PR 1327, branch `feat/ui-like-the-artifact` at 50b44c51, tested 2026-12-24 in a local copy of the place (map from `alpha-test43.rbxl`) with one player and the tester kit. Stopped after about two minutes of play because the PC needed the memory. It stopped inside step 2. Pictures are in `pictures3/`. The account name is painted over in 01.

| Step | State | Result |
|---|---|---|
| 1. Errors | Only joining, Awards and Daily | No error that names a script of ours. Data store warnings, as in any local file. The one script error is `SoundLog:83`, a test script that came with the map copy. `rbxassetid://nil` failed to load many times, also once as a sound, and `rbxassetid://133713057125983` failed too. That second id is not in `src/`. Where the nil comes from was not looked up |
| 2. PC, 1280x720 | 3 of about 20 screens | See below |
| 3. Bigger and odd sizes | Not started | |
| 4. Phones and tablets | Not started | |
| 5. Prompts | Partly | CLIMB IN shows once, with no black Roblox prompt beside it (01). Clicking it, walking away and the controller were not tried |
| 6. First opening of a window | Not valid | Awards opened first by mistake, then Daily. As the second window, Daily's heading was clear of Roblox's buttons. Must be redone after a fresh join |
| 7. Flip | Not started | |
| 8. First screens | Done | Yes, Roblox starts at 1x1. The first line printed `1, 1`, and so did the next three looks, 0.1 s apart. The fourth said 1279x720 |
| 9. Six finds | Not started | |

## Step 2 so far

| Screen | Checker | What I saw |
|---|---|---|
| Hangar, on foot (01) | 0 finds, scale 1 | Menu and CLIMB IN are in the same place as in `docs/screens/game/hangar.jpg`. Differences: SCRAP is a word instead of the icon (expected, the icons are not uploaded), SHOP says "(300)", there is a ninth button LEADERBOARD, and the ADMIN button that only admins see. The tester kit has no "PUT A PART ON" card, so that was not compared |
| Awards (02) | 0 finds | Nothing wrong seen |
| Daily (03) | 5 finds | **The MATCHES tab touches the left edge of the screen**, with no margin, while the rows below start 20 px in. The finds: "Scrap" (four times) is 20 px tall in a box of 16, and "1 MORE!" is 20 in 21. Both look whole in the picture |

The captures don't show Roblox's own round buttons, so "clear of them" comes from the checker's numbers.
