# Studio test of the new weapon effects (about 25 minutes, local copy only)

Goal: stills and error lines that show how the effects of draft PR 1190 really look in Roblox. The judging happens elsewhere. Change no code: report.

## Hard limits

- A local copy in your own Studio window. Never open, save, publish or restore the shared place. Upload nothing.
- Stills of the Studio game view only, with the MCP tool `screen_capture`. No recording of the screen.
- Other sessions use Studio at the same time. Close only windows you opened, stop only processes you started, change no Studio-wide setting.
- The only thing you add outside your temporary folder is one folder with 17 pictures (step 3). Delete exactly that folder at the end. If anything refuses it, stop there and report, and look for no way around it.

## Steps

1. In a new temporary folder, without touching the checked out branch of `D:\projects\Mecha-Protocol`: `git fetch origin tmp/vfx-studio`, then `git archive origin/tmp/vfx-studio` unpacked there. Build with `rojo build default.project.json -o code.rbxl` (`~/.rokit/bin`).
2. Map: a copy of the newest local test copy of the game that other sessions left under `C:\Users\justi\AppData\Local\Temp\claude\` (look for `*.rbxl` of the full game with `ReplicatedStorage.PartModels` in it, not a Rojo build). Known one, from 21 Dec: `C:\Users\justi\AppData\Local\Temp\claude\s\362261830067\scratchpad\dock-test3.rbxl`. Copy it, never edit it. Say which one you took and its date. Then `lune run vfx-studio/place.luau <map copy> code.rbxl vfx-test.rbxl`.
3. The pictures are not uploaded, so this copy reads them from disk: make the new folder `content\textures\mecha-vfx-test` in the Roblox Studio version folder that runs (under `%LOCALAPPDATA%\Roblox\Versions\`), and copy the 17 PNGs of `effects/` into it.
4. Start your own Studio window and open `vfx-test.rbxl` in it (MCP tool `open_place` with `file_path`). Start a playtest with one player. Wait for a line `VFX STATS`.
5. For each name below: on the **client**, `workspace:SetAttribute("VfxShow", name)`, wait for the line `VFX READY <name>`, wait one more second, take a still. The picture stands still until the attribute changes, so there is no hurry.
   `Cannon`, `MachineGun`, `Scattergun`, `Railgun`, `Launcher`, `Mortar`, `Flak`, `Missile`, `Fist`, `Grind`, `Wreck`, `Colors`, `Cannon far`, `Launcher far`
   Each still has five columns: the same effect at five ages, the gun above, the hit below.
6. `Bolts`: shots that fly all the time. Take four stills.
7. `Bot1`, then `Bot4`: the camera follows a bot that fights. Take six stills of each, some seconds apart, while it shoots or is hit.
8. Stop the playtest. Collect from the output: every `VFX READY` line with its real ages, every `VFX PROBLEM`, every `VFX STATS` line, and **every error or warning that names Bursts, Tracers, Hits, Trigger, Rails, Missiles, Shells, GradeEffects, AbilityEffects, ShotFx, Vfx or FxImages** with its stack.
9. If a still is empty, has black or white squares, or a picture fails to load, say so, and try that name once more before you go on. If the first three names all show nothing, stop and report what the output says.
10. Clean up: `save_place` (the local file), `close_place`, close your window, delete `content\textures\mecha-vfx-test`.
11. Put the stills (JPG, each under 1 MB, named after what they show) and the lines of step 8 as `log.txt` into `vfx-studio/result/` on the branch `tmp/vfx-studio`, push only that branch, and report in a few lines. Never touch `dev`, `main` or `feat/weapon-vfx`.
