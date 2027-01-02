# Recheck one fix: the painted "10" covered the arrows on the ground. About 10 minutes

Round 6 found that the big white number on the yard covers some of the arrows on the ground. This branch has your five ids, your swap of the two attachments, and a fix:
while the arrows show, `TargetMark` sets `Transparency = 0` on the painted numbers (`SoloYard.HangarRing.YardLook`, parts `Mark0` to `Mark9`, normally 0.02) on the player's own
screen. Then they should be drawn before every see-through thing, so the arrows lie on top. Nothing gets uploaded this time.

## Rules
- Never open the shared Mecha Protocol place or any published place. Only your own local .rbxl. Don't save to the shared place, publish or merge.
- Leave every Studio window you did not open alone. Before EVERY Studio MCP write, play, save or close, set_active_studio to your own window and check that its name is your
  local file. If another window disconnects when you open yours, stop and report.
- No desktop computer use. Only the Studio MCP. Never press MAKE ME A NEW PLAYER, never buy anything.
- Before opening Studio: 20 GB free on C, and at most one other Studio window in Play. Pick the emulator device BEFORE Play.
- Code: change nothing except step 2, if it applies.

## 1. Build and play
Worktree from `origin/tmp/first-10-mark`. Build as last time, with `batch-test.rbxl` from `D:\projects\mp-test-place\batch-0101\old-2027-01-01\`, into `first-ten-7.rbxl`, `TesterKit` = false.

Groups, one start each: A the PC at 1920x1080, B the 360x640 phone upright, C the same phone on its side, D the iPhone with a notch sideways.
Don't fire. Pictures as in round 6, with the copies of the circle and the arrow on the same spots, because the picture tool leaves out what is always on top: 1.0, 1.4 and 1.8 seconds
after the loading screen is gone, so that the arrows are seen at three places of their way. Check:
1. No arrow is covered or cut by the white number in any of the three pictures. They are whole and red wherever they lie on the white.
2. The number still looks like paint on the ground: no black or white box around it, no jagged edge that you notice at normal size.
3. After the red mech has exploded (group A only): every `Mark0` to `Mark9` under `YardLook` is back at 0.02 on the client. Read it with a script. The same after SKIP (group C).
4. No red errors.

## 2. Only if check 1 or 2 fails
In `makePaintSolid` in `src/client/TargetMark.luau`, set `part.Transparency = 1` in place of 0, so the numbers are gone while the arrows show. Build again and do groups A and B again.
Report both versions with pictures.

## 3. Report
Pass or fail for each check and group, red errors, what you could not test. Push to a new branch `tmp/first-10-pictures-7`: the pictures (`tmp-first-ten/pictures-7/`, the same names as
in round 6, no account name in them) and `lines-7.txt`. Then device view back to default, close your own window without saving anywhere shared, delete the worktree and the files you made
this time. Leave `batch-test.rbxl`.
