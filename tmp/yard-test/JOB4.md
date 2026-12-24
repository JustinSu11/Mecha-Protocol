# The FIGHT button, fourth round

About 25 minutes. New: the FIGHT queue is in this copy. The button itself has no picture yet, so the test presses it through its remote. The player gets into the match from wherever they are.

**Rules.** The same as in JOB.md: local copy only, never the shared place, no uploads, drive C at least 20 GB free, one window of your own, no frame rates. **At most two Studio windows may be open on this PC while one plays.** If two others are open, wait and tell me.

1. New temporary folder, `git archive origin/tmp/yard-test`, build `code.rbxl` and `yard.rbxl` as in JOB.md, open it, run the setup in Edit, save under the same local name.
2. Press Play and wait for `YARDTEST RESULT done` (about 6 minutes). Keep every YARDTEST line and every red error or warning that isn't from Roblox itself, with its time. If a test stops, let the rest run.
3. Still in Play, on the server's side:
   - `YardMech = "giant"`, wait for "the mech is out in the yard", `SlowRise = 16`, `YardStart = true` (it presses FIGHT now). A picture every second from the press until "Loading", then every 2 seconds until the mech stands in the arena. Look at the ground beside the other lifts: no pale strips may show there anymore. `YardEnd = true`.
   - `SlowRise = nil`. Go back into the hangar on foot (X leaves the mech), open the builder at the rig as a player does, and place or paint one block. Then `YardStart = true`. A picture every second. The builder should save and close about 3 seconds before the match, and the mech in the arena should have the changed block. `YardEnd = true`, and open the builder again: is the block still there?
   - The same with the shop open instead of the builder.
4. Push the pictures as `.jpg` and all lines as `output.txt` to `tmp/yard-test/result-4` on the branch `tmp/yard-test-result`. Close your window. Answer with the FAIL lines first, then what looked wrong. No pull request.
