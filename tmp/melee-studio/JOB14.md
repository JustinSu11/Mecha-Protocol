# Studio job, twelfth turn: Buzzsaw with the fix (15 to 20 minutes, no hands)

The rules of `JOB.md` and `JOB3.md` hold: local copies only, never the shared place, no uploads, nothing saved or published, at most one other Studio window open, 20 GB free on C, 14 GB of memory free, never touch another window or Justin's mouse and keyboard, run lune one file at a time.

**Why.** Last turn Buzzsaw won 2 of 40 duels. Its body follows its steering about 0.4 seconds late, so at 2.5 times the speed it drove past by 50 to 80 studs. Now bots on wheels steer to where their enemy will be and brake in time, and a blade reaches 7.5 studs instead of 3. Gorilla didn't change and stays out of this turn.

**Prepare.** `git fetch origin tmp/melee-studio-6` (the whole next version, plus the fix and the test). Same map and same 18 cloak models as last time. Only `duels-normal.rbxl`, with the Workspace attribute `MeleeEqual = true` in edit mode. Red errors of the game about the missing arena don't count.

**First check in the output:** the line with the number of duels says 59 duels, a blade cuts for 30 and reaches 7.5, and a wheel drives 275. If not, the build is from old code: stop and build again.

1. Play until `MELEE RESULT equal done`. 59 duels, about 10 minutes. If Buzzsaw wins 40% or less or 62% or more with the best pilot, its 40 duels run a second time by themselves with another damage (runs 11 to 14), about 7 minutes more.
2. Nobody may leave the floor (`FELL`), and no red errors of the bots, the blades or the repair after a kill (`The mech has no root` came twice last time and must be gone).
3. One short look at a duel from above: does the car drive like a person would, without shaking or circling? One picture.
4. Tables: by enemy and start (cloaked, 350, 700, 1500, 3000), good and medium apart: won, lost, nobody. For `small-700` the seconds from the first hit to the end. How often it came back, and the seconds it was on its enemy.

What the simulation says for 100 duels with the best pilot, against the car and the walker: cloaked 92 and 50, from 350 studs 56 and 36, 700 54 and 34, 1500 48 and 46, 3000 88 and 48. Medium: 96 and 24, 80 and 4, 64 and 24, 64 and 22.

Push to your branch, `tmp/melee-studio/result12`, right after the first round and again at the end. Close your window, clean up, take the plugins out, and write me.
