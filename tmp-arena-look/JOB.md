# See the new arena with its uploaded models: crushing, scale, frame rate

About 50 minutes, in a window of your own. The rules are those of the earlier arena jobs: never the shared place (125952188173765), never
publish, no uploads, no screen recording, no question to Justin and nothing that needs a click from Justin. Before you open the window:
at least 20 GB free on C, at least 17 GB of memory free, at most one other Studio window. Step 7 measures the frame rate, so then no
other window may play. If a script fails, fix that line in your copy, say what you changed and go on.

What is new since `new-arena-test-9`: mechs are the giants now. All wrecks are rebuilt from small houses, vehicles and cranes, with
rocks and dead robots for cover. The small things are not solid. Each player's side builds them near the camera, and a mech that walks
over them stamps them flat or knocks them over. The models and pictures are uploaded, so nothing is made in memory anymore.

1. **Without Studio:** a fresh folder, `git fetch origin tmp/arena-look tmp/new-arena-code-2`, `git archive` both. Build the code with
   `rojo build -o <code.rbxl>`. In `tmp-arena-look/`: `lune run next.luau <new-arena-test-9.rbxl> <code.rbxl> <new-arena-test-10.rbxl>`
   (if there is no 9, take `new-arena-test-8.rbxl`). If `ids.json` is missing, stop and say so.
2. Open `new-arena-test-10.rbxl`, highest graphics quality. In Edit, in a `task.spawn`:
   `local wrecks = require(game.ServerStorage.NewArena.Make)() print(wrecks.kit(), wrecks.small(), wrecks.landmarks(workspace.SoloYard))`,
   then `local look = require(game.ServerStorage.NewArena.Look) look.roll(workspace.SoloYard) look.count(workspace.SoloYard) look.light()`.
   It should say 295 less 15 meshes loaded, and 12 modules and 46 small things. Then **save the file on the disk**, so the work is kept.
   Note the memory of Studio. Pictures with `look.at(name)`: `over`, `air`, `low`, `giant`, `edge`, 1600 wide, into `shots/edit-<name>.jpg`.
   In Edit the small things are missing, that's right. **Is anything white, black, a checkerboard or in the wrong place?**
3. Press Play. The test runs by itself: 16 drives through the wrecks, then a fight of 32 bots. Keep every line that starts with
   `ARENATEST` up to `RESULT`, and every red error. A `STUCK` line is important: its `touches` says what is in the way. Take a picture
   there. Mechs now touch the rocks themselves, so look at the first one that stands against a rock.
4. `workspace:SetAttribute("ArenaStop", true)` on the server. Then the crushing, on the server, one after the other:
   `workspace:SetAttribute("ArenaCrush", "town")`, then `"refinery"`, then `"arch"`. The camera stands still, after 9 seconds a mech walks
   straight through. Pictures 6 seconds after the start (nothing broken yet), one in the middle of the walk with dust, and one after the
   line `crushed:`. In the town and in the refinery about 25 to 40 things should lie flat or have fallen over, and lamps, silos and
   pipes fall away from the mech. Under the arch the mech should walk through without `STUCK`. Say plainly how it looks: do houses
   look stamped or do they vanish, does the dust fit, is anything floating?
5. The pictures for Justin: `workspace:SetAttribute("ArenaView", "scene:town")`, wait 10 seconds, picture, 1600 wide, `shots/town.jpg`. The
   same for `containers`, `powerplant`, `tankfarm`, `crushedcars`, `quarry`, `harbor`, `buildingsite`, `refinery`, `antennas`,
   `robotwreck`, `trainwreck`, `gianthand`, `giantleg`, `platewall`, `scrapheap`, `fallengiant`. Each has a pilot close to the camera and
   a mech. The pilot has to be about 5 studs, the mech 90 to 110. `antennas` and `robotwreck` first put their wreck on site 10. Look at
   every picture before you push it: pilot and mech stand on the ground and are visible, and nothing hides the camera. If one doesn't,
   move it in `play/scenes.luau` and say what you moved.
   In `quarry`, the straight steps are cut stone in the material Limestone, which nobody has seen in Roblox with this color yet. Say
   whether they look like pale, freshly cut rock, or like snow, plastic or sand. If it looks
   wrong, try other colors on it in the open window and report the numbers that looked right.
6. Small things near and far: `ArenaView` = `"6"` (the town from 1,050 studs away) and `"over"`. Do the houses appear all at once or pop
   up while you look? Then the lowest graphics: `settings().Rendering.QualityLevel = Enum.QualityLevel.Level01`, pictures of `over`, `low`,
   `edge` and `6` as `level1-<name>.jpg`. The far backdrop has to show there: hills, wrecks and the stadium in the distance, no hole
   where the real ones end, and no second copy that sticks out of the real ones. Then the highest again.
7. **The frame rate, only with no other window in Play.** Stop Play, `workspace:SetAttribute("ArenaSkip", true)` in Edit, Play again. After
   `RESULT`, on the server: `workspace:SetAttribute("ArenaSpeed", "low giant flats over 6")`, about 6 minutes, don't touch the PC. The same
   with `"low 6"` at `Level07` and at `Level03`. Last time every view had 56 to 60 FPS. Keep the `SPEED` lines.
8. Stop Play. Push the pictures and the lines (`shots/log.txt`) to a new branch `tmp/arena-look-shots`, without the .rbxl files. Close the
   window. Report: what broke in the town, which drives failed and why, the frame rate of each view, what looks wrong, and which four
   pictures you would show Justin first.
