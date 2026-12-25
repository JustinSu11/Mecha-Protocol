# Studio job, second turn: the fixes from the first test (25 minutes)

The rules of `JOB.md` hold: local copies only, never open, save or publish the shared place, upload nothing, don't change the game's code in the repo, don't run the game's tests. One window at a time, and close only the one you opened. No frame rates.

**Before you open a window:** the window of the alpha round is closed, drive C has at least 20 GB free, the memory at least 14 GB free, and at most one other Studio window is open. Justin is awake and may use the PC: never touch a window of Justin's, and if they are using the PC, wait. Look again every 2 minutes, for up to 40 minutes.

Results go to a new branch `tmp/melee-studio-result-2`, folder `tmp/melee-studio/result2`. Push after each step. No pull request.

## Prepare (now, without a window)
As in `JOB.md`, "Prepare", with the same map as last time, from the new code: `git fetch origin tmp/melee-studio tmp/melee-studio-fast`. `test.server.luau` has your thick floor, your walls and the FELL ending now. You need `play.rbxl` (normal), `look.rbxl` (normal), `duels-fast.rbxl` and `duels-normal.rbxl`. Copy the 18 cloak models over with `models.luau` from your last `look.rbxl`, if you still have it. If not, build them once with the plugin as in `JOB.md`, and take the plugin out of the folder right after. The game's 12 cloaking parts are the same as before.

## 1. The look (8 minutes, `look.rbxl`, by day)
1. **Shimmer.** Everything that is a model, such as legs, guns and the cloaking part, is much fainter now. The same pictures as last time: 150 studs before and 2 s after (`fix-150-before.jpg`, `fix-150-after2.jpg`), 60 studs (`fix-60-after2.jpg`), and `Huge` at 150 studs (`fix-huge-150-after2.jpg`). Set your own mech to not armed on the client again. Expected: legs, guns and cloaking part are about as faint as the body, and not gone.
2. **Extinction.** The same two sides as last time, `ext-a.jpg` and `ext-b.jpg`. The approved look is `docs/models/cloaks.jpg`, bottom row, second picture: a thick black and green band round the hem, and deep green light above, without rays. If the band or the light is still clearly off, try the numbers in `src/shared/RemakeCloakExtinction.luau` in your local place only: `wide` and `clear` of `Ribbon` and `Edge`, `GLOWS`, and `clear` of the five `halo`s. At most three tries. Then say which numbers came closest, with a picture of each side.
3. **Gorilla** is rebuilt, with chest armor and two thrusters. It stands at the end of the row in `look.rbxl`: `MeleeShot = "Gorilla"` and `"GorillaBack"`. One picture each: `gorilla-front.jpg`, `gorilla-back.jpg`.

## 2. The duels (10 minutes, no hands needed)
All 40 in `duels-fast.rbxl`, then all 40 in `duels-normal.rbxl`. Keep every line that starts with MELEE and every red error. The lines now also say how many punches a mech threw and how long after its first hit the duel ended. Say in a table for each file: won, lost, nobody, left the floor. If time runs out, stop after the fast ones and say so.

## 3. As a player (7 minutes, `play.rbxl`)
Buzzsaw, the same start as last time: 20 s on a bot with legs and 20 s on one with wheels. Write down cuts a second, damage and seconds with a cut, next to last time (walker 1,468 in 22.5 s, car 1,007 in 23.1 s). Until now all eight blades shared the cuts, also the ones in the air. Now only the ones that touch do.
A question: in `play/stuck.jpg` your own mech wasn't in the picture although it wasn't cloaked. Did your script set the camera at that moment, or was it the game's own camera?

## End
Close your window, take the plugin out of the Plugins folder, delete your temporary folder except the output, push, and write me the tables and what you saw.
