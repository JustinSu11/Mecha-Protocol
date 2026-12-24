# Studio job, eighth turn: melee against guns with the same Power (25 minutes, no hands)

The rules of `JOB.md` and `JOB3.md` hold: local copies only, never the shared place, no uploads, at most one other Studio window open, 20 GB free on C, 14 GB of memory free, never touch another window.

**Why.** Until now the enemies of Buzzsaw (1,480 Power) and Gorilla (1,500) were three mechs with 500 to 880 Power and one with 2,455. So the results don't say whether melee is worth it. This turn puts them against mechs with four machine guns on the same bodies: `gunCar` (1,470 Power, 6,570 health, 110 studs a second) and `gunWalker` (1,540, 6,654, 82).

**What part 1 of the seventh turn turned out to be:** the older bots held on to `full` for 6 to 13 seconds, the new ones let go after about 2, which is what a bot of medium skill is meant to do. So nothing is broken, and that test measured the pilot, not the mech.

**Prepare.** `git fetch origin tmp/melee-studio-4 tmp/melee-studio-fast-4` (same branches, new commits). Build `duels-normal.rbxl` and `duels-fast.rbxl` as before. In both, set the Workspace attribute `MeleeEqual = true` in edit mode.

1. `duels-normal.rbxl`: Play until `MELEE RESULT equal done`. 80 duels, about 10 minutes. "medium" are two bots of medium skill. "good" are two of the best bots, and the melee mech never lets go of its enemy, as a player wouldn't.
2. While they run, one picture each of `gunCar` and `gunWalker`: do the guns point forward, and does nothing stick out in a strange place?
3. `duels-fast.rbxl`: the same 80. Stop when your time is up.
4. Tables for each file: melee mech by enemy, medium and good apart: won, lost, nobody, and how much of the winner was left (median). For the "good" ones also the share of the time after the first hit in which it hits, and how much of it was left at the first hit. Say in a few words what happens in duels that last more than 80 s.

Push to your branch, `tmp/melee-studio/result8`, close your window, clean up, and write me.
