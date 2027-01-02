# Upload two pictures and play the new arrows on the ground. About 12 minutes

Your round 7 pictures went to two art critics. The circle and the arrow over the mech passed. The arrows on the ground didn't: the white "10" under them makes a mess, they look
plainer than the mark, and they stop short of the circle. New on this branch:
- While the arrows show, the numbers on the yard are gone from the player's screen (`LocalTransparencyModifier` = 1 on `Mark0` to `Mark9` in `YardLook`, 0 again afterwards).
- Each arrow is two beams on the same attachments: `MarkGround` in red and `MarkGroundCore` in pale on top of it (`ZOffset` 1). Both pictures are new.
- The row ends at the feet of the red mech, inside the circle, and the first arrow fades in faster.

**Uploads:** Justin typed a standing OK for anything for this game on 2026-12-27, message cmsg_013YcjdT15FMYMxk1Hmrfr8t8xeeXxoe6mdhyd61h9kzcb: "you can upload anything for this
game to my roblox account". These two pictures fall under it.

## Rules
- Never open the shared Mecha Protocol place or any published place. Only your own local .rbxl. Don't save to the shared place, publish or merge.
- Leave every Studio window you did not open alone. Before EVERY Studio MCP write, play, save or close, set_active_studio to your own window and check that its name is your
  local file. If another window disconnects when you open yours, stop and report.
- No desktop computer use. Only the Studio MCP. Never press MAKE ME A NEW PLAYER, never buy anything.
- Before opening Studio: 20 GB free on C, and at most one other Studio window in Play. Pick the emulator device BEFORE Play.
- Code: change only what the steps say. Anything else that is wrong, write down.

## 1. Upload and build
Worktree from `origin/tmp/first-10-mark`. Upload `effects/MarkGround.png` (it changed, so it needs a new id) and `effects/MarkGroundCore.png` as in round 6. Put the two ids into
`src/shared/FxImages.luau` in place of the zeros. `lune run tests/firstFight` has to pass. Build as last time, with `batch-test.rbxl` from
`D:\projects\mp-test-place\batch-0101\old-2027-01-01\`, into `first-ten-8.rbxl`, `TesterKit` = false.

## 2. Play it
Groups: A the PC at 1920x1080, B the 360x640 phone upright, C the same phone on its side, D the iPhone with a notch sideways. One start each.
Don't fire. Four pictures about half a second apart, from the moment the arrows are there, with the copies of the circle and the arrow on the same spots as in round 7. Check:
1. Every arrow shows both: a red body with a dark edge, and a pale core on top of it. The core never flickers, never lies under the red and never sits beside it. If it does, try
   `core.ZOffset` 0.1 and 5 in `makeGround` of `src/client/TargetMark.luau`, and say which one works.
2. No number on the yard, no hole or dark patch where it was. The row of arrows reaches the circle, and no arrow goes over the legs or the body of the red mech.
3. Group A: hold FIRE until the explosion. The arrows, the circle and the arrow over it are gone, and every `Mark0` to `Mark9` has `LocalTransparencyModifier` 0 again. One picture 1
   second after the explosion. Group C: the same after SKIP, without firing.
4. Group A, before firing: walk toward the red mech for 2 seconds. The arrows stay where they are on the ground.
5. No red errors. If "Maximum event re-entrancy depth exceeded" comes again, note the group, the size of the window and what was open.

## 3. Report
Pass or fail for each check and group, red errors, what you could not test. Push to a new branch `tmp/first-10-pictures-8`: the pictures (`tmp-first-ten/pictures-8/`, no account name
in them), `lines-8.txt`, your `src/shared/FxImages.luau`, and `src/client/TargetMark.luau` if you changed it. Then device view back to default, close your own window without saving
anywhere shared, stop the web server, delete the worktree and the files you made this time. Leave `batch-test.rbxl`.
