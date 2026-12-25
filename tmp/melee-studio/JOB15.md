# Studio job, thirteenth turn: Buzzsaw with a pilot's reaction time (15 minutes, no hands)

The rules of `JOB.md` and `JOB3.md` hold: local copies only, never the shared place, no uploads, nothing saved or published, at most one other Studio window open (Justin's own counts), 20 GB free on C, 14 GB of memory free, never touch another window or Justin's mouse and keyboard, keep the window in the background, run lune one file at a time.

**Why.** Last turn Buzzsaw won 36 of 40, and the goal is about half. Its bots steered without any delay, which no pilot can. Now a bot on wheels sees what its enemy does 0.22 seconds late with the best skill and 0.4 with the weakest. Blade damage stays 30 and the reach 7.5. The test tries three delays, to pick one from what Studio shows and not from the simulation.

**Prepare.** `git fetch origin tmp/melee-studio-7`. Same map and same 18 cloak models as last time. Only `duels-normal.rbxl`, with the Workspace attribute `MeleeEqual = true` in edit mode. Red errors of the game about the missing arena don't count.

**First check in the output:** 92 duels, a blade cuts for 30 and reaches 7.5, a wheel drives 275, the best bot steers 0.22 s late. If not, the build is from old code: stop and build again.

1. Play until `MELEE RESULT equal done`. The first 92 duels take about 10 minutes: 20 for each delay of 0.16, 0.22 and 0.28 seconds with the best bots, 16 with medium bots, and 16 with the smaller Buzzsaw that bots drive in matches (`match-...`) against mechs as new players have them. If less than 9.5 minutes have passed, 20 more follow with the delay that came closest to half.
2. **Close the window 15 minutes after you opened it,** also when it isn't through, and keep the output so far.
3. Nobody may leave the floor (`FELL`), and no red errors of the bots, the blades or the repair after a kill.
4. Tables: won, lost, nobody. For each delay by enemy and by start. For medium by enemy and by start. For `match` by enemy, with the seconds from the first hit to the end. No pictures.

What the simulation says, only so you see how far off it is: 71% with 0.16, 47% with 0.22, 28% with 0.28, medium 34%.

Push to your branch, `tmp/melee-studio/result13`, close your window, clean up, take the plugins out, and write me.
