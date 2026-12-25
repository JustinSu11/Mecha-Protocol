# Studio job, tenth turn: weaker blades on a wide floor (20 to 25 minutes, no hands)

The rules of `JOB.md` and `JOB3.md` hold: local copies only, never the shared place, no uploads, at most one other Studio window open, 20 GB free on C, 14 GB of memory free, never touch another window, run lune one file at a time.

**Why.** In the ninth turn melee won 81 of 96 duels at equal Power, Buzzsaw 44 of 48, even from 1,500 studs in the open. That is too strong. The simulation had left out how machine guns spread, and the walls of the narrow floor. With both it matches the eighth and the ninth turn. A blade now deals 24 instead of 42 and cuts within 3 studs instead of 5. The floor of each duel is 2,000 studs wide now instead of 690, so nobody backs into a corner after a few seconds.

**Prepare.** `git fetch origin tmp/melee-studio-4` (same branch, new commits). Only `duels-normal.rbxl`, with `MeleeEqual = true` in edit mode, as last time. No `play.rbxl`. **First check in the output that a blade deals 24 and a punch 128.**

1. Play until `MELEE RESULT equal done`. 102 duels, about 15 minutes. If Buzzsaw wins more than 78% or less than 45% with the best pilot, its 32 duels run a second time by themselves with another damage (runs 11 to 14), which takes about 5 more. The lines `MELEE tally` at the end say how many it won with which damage.
2. Nobody may leave the floor (`FELL`), and no red errors.
3. Tables as in the ninth turn: melee mech by enemy and start, good and medium apart. For `small-700` the seconds from the first hit to the end.

What the simulation says for 100 duels, against the car and the walker. Best pilot: Buzzsaw cloaked 89 and 57, from 350 studs 93 and 82, 700 52 and 76, 1500 31 and 66. Gorilla cloaked 67 and 87, 350 33 and 56, 700 11 and 46, 1500 3 and 15. Medium: Buzzsaw 85 and 65, 63 and 59, 13 and 47, 15 and 36. Gorilla 45 and 69, 5 and 15, 0 and 27, 0 and 11.

Push to your branch, `tmp/melee-studio/result10`, close your window, clean up, take the plugins out, and write me.
