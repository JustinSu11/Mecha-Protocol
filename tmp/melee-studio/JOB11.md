# Studio job, ninth turn: melee against guns with the same Power, with the new Buzzsaw (30 minutes, no hands)

The rules of `JOB.md` and `JOB3.md` hold: local copies only, never the shared place, no uploads, at most one other Studio window open, 20 GB free on C, 14 GB of memory free, never touch another window.

**Why.** In the eighth turn melee won 8 of 64 duels at equal Power. A simulation with the game's own code (`sim/`) showed why, and these are changed now: Buzzsaw has a new, sturdier body with thrusters (2,290 Power), a blade cuts within 5 studs instead of 2 and takes 0.92 energy instead of 1.38, a punch deals 128 and an arm has 590 health, and melee bots keep boosting while their enemy runs. This turn says whether the simulation is right.

**Prepare.** `git fetch origin tmp/melee-studio-4` (same branch, new commits). Only normal speed this time. Build `duels-normal.rbxl` and `play.rbxl` as before. In `duels-normal.rbxl` set the Workspace attribute `MeleeEqual = true` in edit mode. **First check in the output that a blade really deals 42 and a punch 128** (`Parts.list.JunkBlade.cut`, `Parts.list.JunkFist.gun.damage`), or the build is from old code.

1. `duels-normal.rbxl`: Play until `MELEE RESULT equal done`. 102 duels, about 12 minutes. The name of each says the skill and where it starts: `good-1500`, `good-700`, `good-350`, `good-cloaked`, `medium-...`, and `small-700` against a mech with 800 Power.
2. Meanwhile one picture each of the new Buzzsaw and of `gunCarBig` and `gunWalkerBig`, from the front at an angle. Does anything stick out in a strange place, does Buzzsaw stand level, and does it tip over in a fight?
3. `play.rbxl`: get into Buzzsaw (slot 1 of the ready-made mechs, it has a cloaking part here) and drive for two minutes: straight at full boost, tight turns both ways, up a slope, against a wreck, and into a bot until one of you is gone. Pictures from the pilot's camera and from the side: `buzzsaw-front.jpg`, `buzzsaw-side.jpg`, `buzzsaw-back.jpg` (are the thrusters' flames free?), `buzzsaw-cutting.jpg`. Do sparks show where the blades cut, also with 5 studs of air between them? Does the camera see past the tall prow?
4. Tables: melee mech by enemy and start, good and medium apart: won, lost, nobody, median of what the winner had left. For `small-700` the seconds from the first hit to the end.

What the simulation says, with the best pilot (won of 100, against the car and the walker): Buzzsaw cloaked 100 and 99, from 350 studs 94 and 95, 700 57 and 77, 1500 13 and 48. Gorilla cloaked 55 and 84, 350 18 and 56, 700 2 and 26, 1500 0 and 10.

Push to your branch, `tmp/melee-studio/result9`, close your window, clean up, take the plugins out, and write me.
