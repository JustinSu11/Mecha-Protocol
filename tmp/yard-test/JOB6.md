# How fast is the yard with 32 mechs?

About 40 minutes. **This measures frame rates, so run it only when you were told that it's your turn,** with no other Studio window open and nothing else running on the PC. Don't build or render anything meanwhile.

**Rules.** The same as in JOB.md: local copy only, never the shared place, no uploads, at least 14 GB of memory and 20 GB on drive C free, close only your own window.

1. New temporary folder, `git archive origin/tmp/yard-test`, build `code.rbxl` and `yard.rbxl` as in JOB.md, open it, run the setup in Edit. Its answer must say "the look is complete". If it says "without the look", stop and send me the answer.
2. **Five minutes for five fixes of round five.** In Edit, on Workspace: `YardSkip = true`, then press Play. A picture of the whole game view at 16:9 as soon as the player stands at the rig: the camera is turned toward the builder's desk and the whole word BUILD stands to the right of the menu. Open the builder, open its part list with Q, press TEST, press T: keep the SLOW lines with their times (round five had up to 331 ms). Leave the builder and open PARTS in the menu at the left once (the tester kit owns every part): the same, the longest SLOW line there. `YardMech = "small"`, `FightSeconds = 135`, `YardStart = true`, and take a picture of the closing wall from the middle once it stands at 700 studs: the sky and the ground behind it may be tinted a little, not yellow all over. Stop Play, `YardSkip = nil`.
3. In Edit, on Workspace: `YardSpeed = true`. Save under the same local name. Write down the graphics level and the size of the game view, and keep both the same for all runs. Quality for Play: the highest level.
4. Press Play, keep the window in front and the mouse still, and wait for `YARDSPEED RESULT done` (about 12 minutes). It measures everything twice, so we see how much two rounds differ. Keep every YARDSPEED line and every red error. One picture during "32 walk in the yard".
5. The same once more at graphics level 1, as a weak phone draws it. Only the first of the two rounds is needed, then Stop. One picture there too. Set the level back afterwards.
6. Push the pictures as `.jpg` and all lines as `output.txt` to `tmp/yard-test/result-6` on the branch `tmp/yard-test-result`. Close your window. Answer first with what you saw at step 2, then with a table: rows are the four views, columns are "empty", "without the look", "32 parked", "32 walk in the yard", "32 walk on the flat arena", each with frames per second and the slowest 1%.

What counts: 60 frames per second with 32 walking mechs on this PC. The flat arena shows what the mechs cost alone, so what the yard loses against it is what the hangar costs.
