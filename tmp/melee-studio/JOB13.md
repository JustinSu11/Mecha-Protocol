# Studio job, eleventh turn: melee with mechs 2.5 times as fast (25 to 30 minutes, no hands)

The rules of `JOB.md` and `JOB3.md` hold: local copies only, never the shared place, no uploads, nothing saved or published, at most one other Studio window open, 20 GB free on C, 14 GB of memory free, never touch another window or Justin's mouse and keyboard, run lune one file at a time.

**Why.** Every mech drives 2.5 times as fast in the next version. The simulation says melee gets much weaker then, because a fast car runs past its enemy and turns in a circle of 137 studs instead of 55. So a blade deals 30 now instead of 24, a punch 150 instead of 128, and bots on legs go for where their enemy will be. This turn says whether that is right.

**Prepare.** `git fetch origin tmp/melee-studio-5` (the whole next version with the new arena's code, plus the test). Same map and same 18 cloak models as last time. Only `duels-normal.rbxl`, with the Workspace attribute `MeleeEqual = true` in edit mode. The code expects the new arena, the old map is fine: the duels run on floors of their own, 6,000 studs wide, 4,000 studs up. Red errors of the game about the missing arena don't count, but write them down once.

**First check in the output:** the line with the number of duels says that a blade cuts for 30, a punch deals 150 and a wheel drives 275. If not, the build is from old code: stop and build again.

1. Play until `MELEE RESULT equal done`. 118 duels, about 20 minutes. If a mech wins fewer than 40% or more than 62% with the best pilot, its 40 duels run a second time by themselves with another damage (runs 11 to 14), which takes about 7 more each. The lines `MELEE tally` at the end say how many it won with which damage.
2. Nobody may leave the floor (`FELL`), and no red errors of the bots, the blades or the fists.
3. One picture of each melee mech while it fights, only for a check that nothing sticks out or shakes at this speed.
4. Tables: melee mech by enemy and start (cloaked, 350, 700, 1500, 3000), good and medium apart: won, lost, nobody. For `small-700` the seconds from the first hit to the end. How often it came back, and the seconds it was on its enemy.

What the simulation says for 100 duels, against the car and the walker. Best pilot: Buzzsaw cloaked 85 and 25, from 350 studs 76 and 14, 700 65 and 18, 1500 86 and 17, 3000 57 and 31. Gorilla cloaked 30 and 32, 350 25 and 25, 700 22 and 18, 1500 18 and 9, 3000 12 and 15. Medium: Buzzsaw 66 and 24, 75 and 8, 67 and 16, 78 and 19. Gorilla 62 and 45, 54 and 30, 41 and 30, 48 and 23.

Push to your branch, `tmp/melee-studio/result11`, right after the first round and again at the end. Close your window, clean up, take the plugins out, and write me.
