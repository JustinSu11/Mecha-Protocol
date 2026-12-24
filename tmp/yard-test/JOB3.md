# The ride up, third round

About 15 minutes, pictures only. New since the second round: nothing covers the shafts anymore, so the pilot of a huge mech should see it from above from the first moment, on a floor that comes up with it. The arrows on that floor point forward, and the countdown doesn't jump back.

**Rules.** The same as in JOB.md: local copy only, never the shared place, no uploads, drive C at least 20 GB free, at most four other Studio windows, one window of your own, no frame rates.

1. New temporary folder, `git archive origin/tmp/yard-test`, build `code.rbxl` and `yard.rbxl` as in JOB.md, open it, and run the setup in Edit.
2. Still in Edit, set the attribute `YardSkip = true` on Workspace. Save under the same local name and press Play. The tests are skipped, and `YARDTEST ready for pictures` comes after a few seconds.
3. On the server's side: `YardMech = "giant"`, wait for "the mech is out in the yard", `SlowRise = 16`, `YardStart = true`. Take a picture every 2 seconds, from "Loading" until the mech stands in the arena. Then `YardEnd = true`, and wait until it is back in its dock.
4. The same with `YardMech = "small"`.
5. Again with `YardMech = "giant"`, but set `YardView = 9` on the server's side 3 seconds after `YardStart`. That is what the pilot of another tall mech sees. Then `YardView = 0`.
6. Once with `YardMech = "giant"` and `SlowRise = nil`: watch the numbers of the countdown, once per frame if you can (`Workspace`'s match state has the attribute `TimeLeft`, or read the text on the screen). It should go 6, 5, 4, 3, 2, 1 and never up.
7. Look at the pictures: does ground stick into a shaft, does anything flicker or look torn at its edges, can you see through a wall, do white slabs still lie on the ground?
8. Push the pictures as `.jpg` and the lines as `output.txt` to `tmp/yard-test/result-3` on the branch `tmp/yard-test-result`. Close your window. Answer with what looks wrong. No pull request.
