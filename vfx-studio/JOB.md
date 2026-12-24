# Upload the 17 effect pictures, then a third, short Studio look (about 20 minutes)

Two parts. Part 1 puts 17 small pictures (fire, smoke, sparks, no text or logos) on Roblox. Part 2 looks at the effects with these uploaded pictures in a local copy. The judging happens elsewhere. Change no effect code: report.

Justin approved both on 2026-12-24 at 07:21 UTC: he picked "Yes, put them in" on the card "Use these new shots and hits for every weapon?", whose text says "A yes covers uploading the 17 small pictures (fire, smoke, sparks) to Roblox that the effects are made of".

## Hard limits

- Never open, save, publish or restore the shared place. Work in your own Studio window with a local copy.
- Upload only the 17 files named below, once each, to Justin's own account (Conbano01, user 238398814). Nothing else, no money, no sharing or permission settings.
- Stills of the Studio game view only, with the MCP tool `screen_capture`. No recording of the screen.
- Other sessions use Studio at the same time. Close only windows you opened, stop only processes you started (by their id), change no Studio-wide setting.
- If anything refuses a step, stop there and report. Look for no way around it.

## Part 1: upload

1. In a new temporary folder, without touching the checked out branch of `D:\projects\Mecha-Protocol`: `git fetch origin tmp/vfx-studio` and `git worktree add` (or a fresh clone) for `tmp/vfx-studio`.
2. The files are `effects/*.png`: Arc, Billow1, Billow2, Blaze1, Blaze2, Ember, Flare, Glow, Haze, Heart, Jet1, Jet2, Molten, Needle, Ring, Shard, Star. Count them: 17.
3. Look first whether some are already there: read `vfx-studio/ids.txt` on the branch if it exists, and skip those names.
4. The way that worked before without a prompt: a small web server on 127.0.0.1 that serves only that `effects` folder, and the `upload_image` tool of the Studio connector with each address. Give each the name `Mecha FX <file name>`, such as `Mecha FX Blaze1`.
5. Write each id into `vfx-studio/ids.txt` at once (`Blaze1 123456789`), before the next upload, so that nothing gets uploaded twice if something stops. If an upload ends without an id, look in the inventory for its name before you try again.
6. Stop the web server.
7. Fill `src/shared/FxImages.luau` with them: `local FxImages: { [string]: string } = {` then one line per picture, sorted by name, `\tArc = "rbxassetid://123456789",`, then `}`. Keep the comment at the top and the `return`. Commit both files and push `tmp/vfx-studio` now, before part 2.

## Part 2: the third look

8. Build with `rojo build default.project.json -o code.rbxl` (`~/.rokit/bin`). Map: a copy of the newest full copy of the game that other sessions left under `C:\Users\justi\AppData\Local\Temp\claude\` (a `*.rbxl` with `ReplicatedStorage.PartModels` in it). Copy it, never edit it. If there is a newer one than last time (23 Dec, 22:20), take that and say which. Then `lune run vfx-studio/place.luau <map copy> code.rbxl vfx-test.rbxl`. It has to print `pictures: uploaded`.
9. Start your own Studio window with `vfx-test.rbxl` and a playtest with one player. Wait for a line `VFX STATS`. Then wait 20 more seconds, so that the pictures load.
10. For each name: on the **client**, `workspace:SetAttribute("VfxShow", name)`, wait for `VFX READY <name>`, and take the still **within 8 seconds** of it. The next one starts by itself 13 seconds after the last one was ready.
    `Cannon`, `Scattergun`, `Railgun`, `Launcher`, `Mortar`, `Flak`, `Missile`, `Wreck`, `Colors`, `Cannon phone`, `Launcher phone`
11. `Bolts`: six stills. Two railguns fire every 0.4 seconds above the other guns, both inside the picture now. At least three stills have to show a beam, one of them from the very start of a beam.
    `Emp`: it runs 8 times slower now and prints `VFX EMP starts` each time. Stills 1, 2, 3 and 3.7 seconds after that line.
    Then `workspace:SetAttribute("VfxSky", "Cloudy")` and again `Cannon`, `Bolts` (two stills with a beam) and `Emp` (at 2 and 3.7 seconds). Set `VfxSky` back to `Clear`.
12. `Volley 36`: four stills, then 20 seconds of `VFX STATS`. Then set `VfxShow` to `""` and take the attachment count of each `VFX STATS` line for 60 seconds. The test cleans its own stage, so `Burst` and `Shot` have to fall to about zero by themselves.
13. `Bot1`: three stills while it shoots.
14. Collect every line that starts with `VFX`, and **every error or warning that names Bursts, Tracers, Hits, Trigger, Rails, Missiles, Shells, GradeEffects, AbilityEffects, ShotFx, Vfx or FxImages**, or a picture that doesn't load, with its stack.
15. Answer in one line each: Do all pictures load (no missing or white squares)? Do the flames of each gun start at the end of its barrel, and the mortar's at the mouth of its raised barrel? Is a blast in front of a block solid, or does the block show through? Is the smoke dark brown-gray, and the dust the color of the ground? Do the railgun beams have soft edges and ends? Does the dome of the EMP show against the sky?
16. Close your window without saving. Put the stills (JPG, each under 1 MB, named after what they show) and the lines of steps 12, 14 and 15 as `log.txt` into `vfx-studio/result-3/` on `tmp/vfx-studio`, push only that branch, and report in a few lines with the 17 ids. Never touch `dev`, `main` or `feat/weapon-vfx`.
