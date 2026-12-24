# Two fixes from round four, fifth round

About 12 minutes. New: the shafts get dug one by one behind the loading screen, and the lids over the lifts are open before it goes away.

**Rules.** The same as in JOB.md and JOB4.md: local copy only, never the shared place, no uploads, no frame rates, at least 14 GB of memory and 20 GB on drive C free, one window of your own, at most two Studio windows on the PC while one plays.

1. New temporary folder, `git archive origin/tmp/yard-test`, build `code.rbxl` and `yard.rbxl` as in JOB.md, open it, run the setup in Edit, save under the same local name.
2. Press Play and wait for `YARDTEST RESULT done` (about 5 minutes). Keep every YARDTEST line and every red error. The lines with SLOW say when the server or the screen stopped for more than 120 ms. Before the fix there was one of about 1,000 ms right before "Loading". Now there may be none over about 200 ms there.
3. By hand: `YardMech = "giant"`, wait for "the mech is out in the yard", `YardStart = true`. A picture as soon as the loading screen is gone, one a second later, one when the mech is up. The first one must show the arena and the open shaft, no rusty ceiling. Then the same with `YardMech = "small"`: the pilot must see the sky over the shaft right away.
4. When a mech stands in the arena: one picture of the ground beside two other lifts, from about 1,000 studs away. No pale strips may lie there.
5. Push the pictures as `.jpg` and all lines as `output.txt` to `tmp/yard-test/result-5` on the branch `tmp/yard-test-result`. Close your window. Answer with the FAIL and SLOW lines first, then what looked wrong. No pull request.
