# Second Studio look at the weapon effects (about 25 minutes, local copy only)

Goal: stills that show whether the fixes in draft PR 1190 work in Roblox, and whether every effect stands out from the new bright skies (branch feat/bright-skies, already merged into this test branch, and set by the test itself). The judging happens elsewhere. Change no code: report. The first look is in `vfx-studio/result-1/`.

## Hard limits

- A local copy in your own Studio window. Never open, save, publish or restore the shared place. Upload nothing.
- Stills of the Studio game view only, with the MCP tool `screen_capture`. No recording of the screen.
- Other sessions use Studio at the same time. Close only windows you opened, stop only processes you started, change no Studio-wide setting.
- The only thing you add outside your temporary folder is one folder with 17 pictures (step 3). Delete exactly that folder at the end. If anything refuses it, stop there and report, and look for no way around it.

## Steps

1. In a new temporary folder, without touching the checked out branch of `D:\projects\Mecha-Protocol`: `git fetch origin tmp/vfx-studio`, then `git archive origin/tmp/vfx-studio` unpacked there. Build with `rojo build default.project.json -o code.rbxl` (`~/.rokit/bin`).
2. Map: a copy of the newest full copy of the game that other sessions left under `C:\Users\justi\AppData\Local\Temp\claude\` (a `*.rbxl` with `ReplicatedStorage.PartModels` in it, not a Rojo build). Last time it was `...\s\104320500373\scratchpad\bay\map.rbxl` (23 Dec, 22:20). Copy it, never edit it. Say which one you took and its date. Then `lune run vfx-studio/place.luau <map copy> code.rbxl vfx-test.rbxl`.
3. Make the new folder `content\textures\mecha-vfx-test` in the Roblox Studio version folder that runs (under `%LOCALAPPDATA%\Roblox\Versions\`), and copy the 17 PNGs of `effects/` into it. They changed since the first look, so take them from this branch.
4. Start your own Studio window with `vfx-test.rbxl` and a playtest with one player. Wait for a line `VFX STATS`.
5. For each name below: on the **client**, `workspace:SetAttribute("VfxShow", name)`, wait for the line `VFX READY <name>`, and take the still **within 8 seconds** of it. After that the flames at the guns vanish. The next name starts by itself 13 seconds after the last one was ready, so expect a pause.
   `Cannon`, `MachineGun`, `Scattergun`, `Railgun`, `Launcher`, `Mortar`, `Flak`, `Missile`, `Fist`, `Grind`, `Wreck`, `Colors`, `Cannon far`, `Launcher far`
   Each still has five columns: the same effect at five ages, the gun above, the hit below.
6. `Bolts`: shots that fly all the time, and two railguns. Six stills, at least two of them while a railgun beam shows.
   `Emp`: the wave of an EMP, once a second. Six stills at different moments, at least two of them when it is almost at its full size.
   Then, on the client, `workspace:SetAttribute("VfxSky", "Cloudy")` and again `Cannon`, `Railgun`, `Colors`, `Bolts` and `Emp`, two stills each. Set `VfxSky` back to `Clear`.
7. `Volley 12`, then `Volley 36`: two walls full of guns that shoot at each other, as a spectator sees them. Four stills of each, then let each run for 40 seconds, so three `VFX STATS` lines come. After the last one set `VfxShow` to `Cannon`, wait 45 seconds, and note how many attachments the next `VFX STATS` line has. That number has to fall back.
8. `Bot1`, then `Bot4`: the camera follows a bot that fights. As last time, set the ReplicationFocus of the player to that bot and move the others about 250 studs next to it, on the server. Four stills of each while it shoots or is hit.
9. Stop the playtest. Collect every line that starts with `VFX`, and **every error or warning that names Bursts, Tracers, Hits, Trigger, Rails, Missiles, Shells, GradeEffects, AbilityEffects, ShotFx, Vfx or FxImages** with its stack.
10. Look at your stills and answer in one line each: Do the sparks fly head first, away from the hit? Do the flames of a gun point the way it shoots, and start at its barrel? Is there a flash in `Cannon far`? Does the smoke behind a shot fade at both ends? Is the sky bright blue with white clouds, and does anything disappear in front of it?
11. Clean up: close your window without saving, delete `content\textures\mecha-vfx-test`.
12. Put the stills (JPG, each under 1 MB, named after what they show) and the lines of steps 7, 9 and 10 as `log.txt` into `vfx-studio/result-2/` on the branch `tmp/vfx-studio`, push only that branch, and report in a few lines. Never touch `dev`, `main` or `feat/weapon-vfx`.
