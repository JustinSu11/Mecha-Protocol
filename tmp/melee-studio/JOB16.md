# Studio job, fourteenth turn: Buzzsaw with 22 damage (15 minutes, no hands)

The rules of `JOB.md` and `JOB3.md` hold: local copies only, never the shared place, no uploads, nothing saved or published, at most one other Studio window open (Justin's own and the film's small upload window count), 20 GB free on C, 14 GB of memory free, never touch another window or Justin's mouse and keyboard, keep the window in the background, run lune one file at a time.

**Why.** With a pilot's reaction time Buzzsaw still won 46 of 60. The goal is about half, so a Junk blade cuts for 22 instead of 30 now. The simulation, fitted to your last 92 duels, expects 57% for the best bots and 30 to 40% for medium ones.

**Prepare.** `git fetch origin tmp/melee-studio-8`. Same map and same 18 cloak models as last time. Only `duels-normal.rbxl`, with the Workspace attribute `MeleeEqual = true` in edit mode. Red errors of the game about the missing arena don't count.

**First check in the output:** 64 duels, a blade cuts for 22 and reaches 7.5, a wheel drives 275, the best bot steers 0.22 s late. If not, the build is from old code: stop and build again.

1. Play until `MELEE RESULT equal done`. The first 64 duels take about 9 minutes: 40 with the best bots, 16 with medium bots, and 8 with the smaller Buzzsaw that bots drive in matches (`match-...`) against mechs as new players have them. Then 20 more follow by themselves: with 18 if Buzzsaw won more than 62%, with 26 if it won fewer than 40%, else with 22 again.
2. **Close the window 15 minutes after you opened it,** also when it isn't through, and keep the output so far.
3. Nobody may leave the floor (`FELL`), and no red errors of the bots, the blades or the repair after a kill.
4. Tables: won, lost, nobody. For the best bots by damage (the number in `good-22-...`), by enemy and by start. For medium by enemy and by start. For `match` by enemy, with the seconds from the first hit to the end. No pictures.

Push to your branch, `tmp/melee-studio/result14`, close your window, clean up, take the plugins out, and write me.
