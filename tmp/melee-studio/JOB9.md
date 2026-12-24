# Studio job, seventh turn: what made Buzzsaw worse, and which way a beam lies (30 minutes, almost no hands)

The rules of `JOB.md` and `JOB3.md` hold: local copies only, never the shared place, no uploads, at most one other Studio window open, 20 GB free on C, 14 GB of memory free, never touch another window.

Two answers are wanted, and each part says when to stop.

**Prepare.** `git fetch origin tmp/melee-studio-4 tmp/melee-studio-fast-4` (same branches, new commits). Build `duels-normal.rbxl`, `duels-fast.rbxl` and `look.rbxl` as before.

## 1. Which change did it (6 minutes, `duels-normal.rbxl`)

In edit mode set the Workspace attribute `MeleeArms = true` in that local place, then Play and read until `MELEE RESULT arms done`. It is 40 duels of Buzzsaw and cloaked Buzzsaw against `full`, 8 for each of five versions of the bots, mixed:

| name | what it is |
|---|---|
| `before` | the bots of the sixth turn |
| `fixed` | a mech with guns no longer counts as wedged between wrecks while its enemy holds it in place, or because it is slow |
| `before-nolead`, `fixed-nolead` | the same two without driving a quarter of a second ahead |
| `fifth-turn` | the bots of the fifth turn, that won 9 of 12 |

Keep every `MELEE` line, also the `trace` ones, in `result7/arms.txt`. Make a table: won, lost, none, share of the time after the first hit in which it hits, and the two numbers after `straight ahead`, for each version.

- If `fifth-turn` wins at most 2 of 8 as well, the bots aren't the cause. Say so, skip part 3, and go on with part 2.
- If `fixed` doesn't win at least 2 more than `before`, skip part 3 as well.

## 2. The beams (8 minutes, `look.rbxl`)

1. Play, wait for `MELEE RESULT row stands`. `MeleeShot = "ProbeFront"` and `"ProbeTop"`: `probe-front.jpg`, `probe-top.jpg`. A red beam of 20 by 6 studs goes through a green ball of 1 stud. **Say in which of the two it is a wide band and in which only a line or nothing.** That decides everything below.
2. In the same Play: `ext-10-a.jpg` and `ext-10-b.jpg` (the same two cameras as `ext-9`), `god-10.jpg` (`MeleeShot = "God"`), `railgun-10.jpg` (`"Railgun"`), `seeker-10.jpg` (`"Seeker"`). The railgun and the seeker are parts of the game that have flat rings too. If your map has no model for one, leave it out.
3. Stop. In edit mode set the Workspace attribute `FlatByZ = true` (the beams as they are in the game today), Play again and take the same five: `ext-9b-a.jpg`, `ext-9b-b.jpg`, `god-9b.jpg`, `railgun-9b.jpg`, `seeker-9b.jpg`.
4. Expected without the attribute: a slim black band with green in it round the hem of Hollow Shroud and **no straight vertical edges**, and a corona round the black disc of the God cloak. Say for each part which of the two looks better, and whether the railgun or the seeker changes so much that Justin would notice.

## 3. All duels again (15 minutes, only if part 1 says `fixed` is better)

`MeleeArms` off. 48 duels in `duels-normal.rbxl`, 48 in `duels-fast.rbxl`, with the same tables as in the sixth turn. If time runs out, normal first.

Push to your branch, `tmp/melee-studio/result7`, after each part. Close your window, clean up, and write me.
