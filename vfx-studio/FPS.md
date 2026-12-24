# What the new weapon effects cost with 32 mechs (about 12 minutes, needs a quiet PC)

One playtest in a local copy that switches between no effects, the new ones and the ones of `dev`, while 32 mechs walk and shoot at each other.

Hard limits: own Studio window with a local copy, never open, save or publish the shared place, upload nothing, no screen recording, close and stop only what you started, change no Studio-wide setting.

1. Check first that no other session plays a test in Studio right now, and note the free memory and how many Studio windows are open. If another one plays a test, wait for it.
2. In a new temporary folder: a worktree of `origin/tmp/vfx-fps` and one of `origin/dev`. Build both with `rojo build default.project.json` (`code.rbxl` and `code-dev.rbxl`).
3. `lune run vfx-studio/place.luau <the map copy of the last look> code.rbxl vfx-fps.rbxl code-dev.rbxl`. It starts 32 walking mechs and no bots.
4. Open `vfx-fps.rbxl` in your own window, playtest with one player, and wait 30 seconds.
5. On the client: `workspace:SetAttribute("VfxShow", "Load 2")`. It takes 2 minutes and prints nine lines `VFX LOAD round ...`. Take no pictures meanwhile and leave the window in front.
6. Then `Load 4`, another 2 minutes, and `Load 2 phone`, another 2 minutes. The last one shows the lighter effects of a phone, but only for the new ones.
7. Take one still while `Load 4` shows the new effects in a run of its own (after all numbers are in).
8. Collect all `VFX` lines, and every error or warning that names Bursts, Tracers, Rails, ShotFx, Vfx or VfxTest. Close your window without saving.
9. Put them as `log.txt` with the still into `vfx-studio/result-fps/` on `tmp/vfx-fps`, push only that branch, and report the average of each kind.
