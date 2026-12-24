# Shield refill test in a local Studio copy (about 10 minutes)

Tests draft PR 1180. Everything happens in a LOCAL file in a new Studio window. Other sessions use Studio on this PC at the same time.

Never: open, save or publish the shared place "Mecha Protocol" (125952188173765); touch, close or type into a Studio window you didn't open; switch the branch of D:\projects\Mecha-Protocol; record the screen; upload anything.

1. New temporary folder `T`. In D:\projects\Mecha-Protocol: `git fetch origin tmp/shield-test`, then `git archive origin/tmp/shield-test src default.project.json rokit.toml tmp-shield | tar -x -C T`.
2. In `T`: `~/.rokit/bin/rojo.exe build -o code.rbxl`.
3. Base map: any saved local .rbxl with the real map, as new as you can find, for example the file another session used for a local test copy (look for `*.rbxl` under `C:\Users\justi\AppData\Local\Temp\claude`, newest first, bigger than 5 MB). Copy it to `T\map.rbxl`, never edit the original.
4. `lune run tmp-shield/place.luau map.rbxl code.rbxl shield-test.rbxl` (lune is in `~/.rokit/bin`). It swaps the scripts and adds two test scripts called ShieldTest.
5. Start a second Studio window and open `T\shield-test.rbxl` there with the Studio MCP tool `open_place` (`file_path`). Check with `list_roblox_studios` that you act on this window only.
6. Start Play (one player). Don't press anything in the game. The test starts by itself after about 15 seconds and takes about 2 minutes 15 seconds.
7. Take a `screen_capture` within 5 seconds after the output shows `SHIELDSHOT full`, one after `SHIELDSHOT broken`, and one after `SHIELDSHOT refilled`. If you can't be that quick, skip a picture and say so.
8. When the output shows `SHIELDTEST RESULT`, read both with `execute_luau`: in the Server data model `return workspace:GetAttribute("ShieldTestResult")`, in the Client data model `return workspace:GetAttribute("ShieldTestClient")`. If no result shows after 5 minutes, get the console output and stop.
9. Read the console output once and copy every red error that names MechHealth, Damage, Shields, Hud, MechSounds, PartInfo or ShieldTest.
10. Stop Play, `save_place` (the local file), `close_place`. Close only your own window. Leave the folder `T`.

Report back: both results word for word, the errors, the pictures (what you see in each: is there a bubble around the mech, what does the HUD say), which base map you used, and anything you had to do differently.
