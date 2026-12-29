# The second update after the live playtest (2026-12-29)

What is in it, on top of version 493 (`30a0e257`): the bots that all stopped for 3 seconds (PR 1530), the FEEDBACK button in the hangar's MENU (PR 1532), and the frame drops while a mech walks (PR 1533).
Since 2026-12-28 evening Justin's Roblox group owns the game, no longer Danny. Same game, same places, same numbers. **Never publish, never restore a version.**

**Part 1, then wait for my message.** Shared place, one window, Edit:
1. Does it open for Justin's account as before, and which version is it? `MechaCode` from the plugin of commit 2dbaa93d (its new code is `30a0e257`): `"check"` has to answer with 0 differ.
2. `loads.luau` of this folder: every picture, sound and animation has to load in the place of the group. Write me every line that isn't fine. Then a Play of 1 minute in the hangar: red or yellow lines about
   permission, and look once that the mechs, the hangar and the arena aren't grey or missing.
3. The icon job of branch `tmp/feedback-icon-upload` (`tmp-feedback-icon/JOB.md`, steps 2, 3 and 5 without deleting the branch): one picture to Justin's account. Justin, 2026-12-27 20:02 UTC,
   cmsg_013YcjdT15FMYMxk1Hmrfr8t8xeeXxoe6mdhyd61h9kzcb: "you can upload anything for this game to my roblox account". If Studio now offers only the group as the owner, stop and tell me.
4. Write me the ID and leave the window open. I put the ID into the code and push `code/CodeSwap.rbxm`, about 5 minutes.

**Part 2, the code.** As in SHARED4.md, part 1: plugin, `"before"` with 0 differ, backup number (save once first only if something changed since the last version), `"swap"` with 0 differ, no attribute left.

**Part 3, the test, about 15 minutes, in Play:**
1. A match on The Mechyard with 15 bots, walk 2 minutes across meadow and open ground: frames as in the frame drop thread's test (57 to 59 FPS there), and while walking and after standing still for 2 seconds,
   plants and stones stand all around the mech, none missing in rings or stripes. One picture while it walks.
2. The bots keep moving and fighting for the whole match, no `shapecast` error.
3. MENU open in the hangar, on the PC and on an iPhone 14 held sideways: FEEDBACK with its icon after LEADERBOARD, nothing overlaps, ADMIN still last. A picture of both. Pressing it in Studio only gives a warning.

Passed: save. Its version number.

**Part 4, Dry Dock's place** (117… is in my message, not here): as last time, open, `"before"`, backup number, `"swap"`, 0 differ. Then this time **one match in Play there**, walking on its ground with the same look at plants and
stones, frames, red errors, up to the results. Save only if it passed. Its version number.

Close the windows, take out plugins and job files, and write me: the numbers, what passed, red errors, pictures. PC rules as always: mouse and keys quiet for 3 minutes before a window opens, no Roblox player running.
