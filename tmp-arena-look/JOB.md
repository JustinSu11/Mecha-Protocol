# Try the new arena in Studio: the step for the shared place, driving, crushing, the closing edge

About 55 minutes, in a window of your own, with a local file. Never the shared place (125952188173765), never publish, no uploads, no
screen recording, no question to Justin and nothing that needs a click from Justin. Before you open the window: at least 20 GB free on
C, at least 17 GB of memory free, at most one other Studio window. Leave the frame rate out,
the alpha thread measures it together with the hangar. If a script fails, fix that line in your copy, say what you
changed and go on.

What is new since the last test: the arena stands 16,200 studs beside the hangar, a plugin builds it with the uploaded models, the way it
will be done in the shared place, and the code is the one version that Justin publishes (branch `tmp/everything`). Mechs are the giants: all wrecks are small
houses, vehicles and cranes, with rocks and dead robots for cover. The small things are not solid. Each player's side builds them near
the camera, and a mech that walks over them stamps them flat or knocks them over.

1. **Without Studio:** a fresh folder, `git fetch origin tmp/arena-look tmp/arena-place tmp/hangar-place tmp/everything`, `git archive` all
   four.
   Build the code with `rojo build -o <code.rbxl>`. In `tmp-arena-look/`:
   `lune run trial.luau <Documents\MechaProtocol-playtest\alpha-20261222\alpha-test53.rbxl> <code.rbxl> <new-arena-test-11.rbxl>`.
   Keep what it prints.
2. **The step for the shared place, tried here first.** Put `tmp-arena-place/ArenaPlace.rbxmx` and
   `tmp-hangar-place/HangarPlace.rbxmx` into the Plugins folder (if the second one is there already, replace it) and open
   `new-arena-test-11.rbxl`, highest graphics quality. Output shows `ARENA plugin is there and waits`. In Edit:
   `workspace:SetAttribute("MechaArena", "build")`. It takes about 8 minutes. Wait for `ARENA OK, build, <s> s`. Keep every line that
   starts with `ARENA`, note the seconds and the memory of Studio before and after. If it ends with `ARENA WRONG`, copy all of its lines and
   report them at once, before anything else. **Save the file on the disk**, and copy it to
   `new-arena-test-11-before.rbxl` (step 8 needs it). Then `workspace:SetAttribute("MechaArena", "done")`, wait for `ARENA OK, done`, save
   again, and take both plugins out of the Plugins folder: this window keeps them, and other windows don't get them.
   Another round waits for this file, so before you go on: `lune run clean.luau <new-arena-test-11.rbxl>
   D:\projects\mp-alpha-copies-20261224\everything-arena.rbxl`, and **report right then** that it's there, with the path, its size, the
   seconds of the build and every `ARENA` line. Then go on without waiting for an answer.
   **The new hangar after it,** which nobody has tried yet: `workspace:SetAttribute("MechaHangarCopy", true)`, then
   `workspace:SetAttribute("MechaHangar", "build")`, wait for a line that starts with `HANGAR OK` or `HANGAR WRONG`, then `"done"` the same way.
   About 2 minutes. Keep every line that starts with `HANGAR` and report them with step 3. Don't save it into
   `new-arena-test-11.rbxl`, other rounds read that file. The look below goes on in this window, with the new hangar in it.
3. Pictures in Edit: `local look = require(game.ServerStorage.NewArena.Look) look.light()`, then `look.at(name)` with `over`, `air`, `low`,
   `giant`, `edge`, and site `look.at(4)`, 1600 wide, into `shots/edit-<name>.jpg`. The small things are missing in Edit, that's right.
   **Is anything white, black, a checkerboard or in the wrong place?** Go close to one wall of a wreck (30 studs): is its picture sharp?
   The pictures were made with 2048 pixels and read back as 1024 after the upload.
4. Press Play. The test runs by itself: the game's own change of wrecks two to eight times (`change` lines), 16 drives through the
   wrecks, then a fight of 32 bots. Keep every line that starts with `ARENATEST` up to `RESULT`, and every red error. In a `change` line
   "off their site" has to be 0, and more than 200 ms for the slowest step is worth a note. A `STUCK` line is important: its `touches` says
   what is in the way. Take a picture there. Mechs drive 2.5 times as fast now, so also say whether any of them flies off a hill, tips
   over or shakes.
5. `workspace:SetAttribute("ArenaStop", true)` on the server. Then the crushing, on the server, one after the other:
   `workspace:SetAttribute("ArenaCrush", "town")`, then `"refinery"`, then `"arch"`. The camera stands still, after 9 seconds a mech walks
   straight through. Pictures 6 seconds after the start (nothing broken yet), one in the middle of the walk with dust, and one after the
   line `crushed:`. In the town and in the refinery about 25 to 40 things should lie flat or have fallen over, and lamps, silos and
   pipes fall away from the mech. Under the arch the mech should walk through without `STUCK`. Say plainly how it looks: do houses
   look stamped or do they vanish, does the dust fit, is anything floating?
6. **The closing edge on hills**, on the server: `workspace:SetAttribute("ArenaClosing", "hill")`, wait 5 seconds, picture; again 40
   seconds later while it moves; then `"pit"` and `"ring"` the same way, then `workspace:SetAttribute("ArenaClosing", nil)`. The yellow
   line with black stripes has to lie on the ground, up and down every slope. The see-through wall has to stand on the ground without a
   gap and rise over it in steps. Say whether the wall colors the view, whether the line jumps when it moves, and whether a step looks
   broken. Then the walls around the lifts: `workspace:SetAttribute("ArenaWalls", true)`, `ArenaView` = `"walls:1"` and `"in:1"`, one
   picture each, then `ArenaWalls` = `false`.
7. The pictures for Justin: `workspace:SetAttribute("ArenaView", "scene:town")`, wait 10 seconds, picture, 1600 wide, `shots/town.jpg`. The
   same for `containers`, `powerplant`, `tankfarm`, `crushedcars`, `quarry`, `harbor`, `buildingsite`, `refinery`, `antennas`,
   `robotwreck`, `trainwreck`, `gianthand`, `giantleg`, `platewall`, `scrapheap`, `fallengiant`. Each has a pilot close to the camera and
   a mech. The pilot has to be about 5 studs, the mech 90 to 110. `antennas` and `robotwreck` first put their wreck on site 10. Look at
   every picture before you push it: pilot and mech stand on the ground and are visible, and nothing hides the camera. If one doesn't,
   move it in `play/scenes.luau` and say what you moved.
   In `quarry`, the straight steps are cut stone in the material Limestone, which nobody has seen in Roblox with this color yet. Say
   whether they look like pale, freshly cut rock, or like snow, plastic or sand. If it looks wrong, try other colors on it in the open
   window and report the numbers that looked right.
   Then small things near and far: `ArenaView` = `"6"` (the town from 1,050 studs away) and `"over"`. Do the houses appear all at once or
   pop up while you look? Then the lowest graphics: `settings().Rendering.QualityLevel = Enum.QualityLevel.Level01`, pictures of `over`,
   `low`, `edge` and `6` as `level1-<name>.jpg`. The far backdrop has to show there: hills, wrecks and the stadium in the distance, no
   hole where the real ones end, and no second copy that sticks out of the real ones. Then the highest again.
8. **The way back.** Stop Play and close the file. Put `ArenaPlace.rbxmx` back, open `new-arena-test-11-before.rbxl`, and in Edit
   `workspace:SetAttribute("MechaArena", "undo")`, wait for `ARENA OK, undo` and note the seconds.
   Look once at the old arena around the hangar: ground, lifts and wrecks are there again. Don't save this.
9. Push the pictures and all lines (`shots/log.txt`) to the branch you may push to, without the .rbxl files. Close the window, check that
    both plugins are out of the Plugins folder. Report: the seconds and any line of the build and the undo, what broke in the town,
    which drives failed and why, what looks wrong, and which four pictures you would show Justin first.
