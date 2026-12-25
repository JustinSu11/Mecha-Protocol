# See the first arena after its critic in Roblox, and measure its frame rate

About 55 minutes, in a window of your own, with a local file. Never the shared place (125952188173765), never publish, no uploads, no
screen recording, no question to Justin and nothing that needs a click from Justin. Never touch a window of another thread or of Justin
(RoomNoita is another game of theirs). Before you open the window: at least 20 GB free on C, at least 17 GB of memory free, at most one
other Studio window. If a script fails, fix that line in your copy, say what you changed and go on.

What is new since the last look (JOB.md): twelve rounds with a critic. New rocks, cliffs in layers, eleven ground pictures, ten reworked
sites, a torn giant robot, 170 heaps of fallen blocks, light beams on all lifts, a stadium with eight colored sectors. All models and
pictures are the uploaded ones.

1. **Without Studio:** a fresh folder, `git fetch origin tmp/arena-look tmp/arena-place tmp/arena-critic-wip`, `git archive` all three.
   Build the code of `tmp/arena-critic-wip` with `rojo build -o <code.rbxl>`. In `tmp-arena-look/`:
   `lune run trial.luau <Documents\MechaProtocol-playtest\alpha-20261222\alpha-test53.rbxl> <code.rbxl> <new-arena-test-12.rbxl>`.
   Keep what it prints.
2. Put `tmp-arena-place/ArenaPlace.rbxmx` into the Plugins folder (replace an older one) and open `new-arena-test-12.rbxl`, highest graphics
   quality. Output shows `ARENA plugin is there and waits`. In Edit: `workspace:SetAttribute("MechaArena", "build")`. It takes about 15
   minutes, an estimate. Wait for `ARENA OK, build, <s> s`. Keep every line that starts with `ARENA`, note the seconds and the memory of
   Studio before and after. If it ends with `ARENA WRONG`, copy all of its lines and report them at once, before anything else.
   **Save the file on the disk**, then `workspace:SetAttribute("MechaArena", "done")`, wait for `ARENA OK, done`, save again, and take the
   plugin out of the Plugins folder. Then `lune run clean.luau <new-arena-test-12.rbxl>
   D:\projects\mp-alpha-copies-20261224\everything-arena-2.rbxl`, and report right then that it's there. Go on without waiting for an answer.
3. **One picture from Edit first:** `require(game.ServerStorage.NewArena.Look).at("over")`, then `"air"`, 1600 wide,
   `shots2/edit-<name>.jpg`. Don't call `look.light()`: Play has to show the game's own light, and the light in Edit doesn't matter. Is anything white, black, a checkerboard, floating or in the wrong place? If so, report it at once.
4. Press Play. The test runs by itself: the game's change of wrecks (`change` lines), 16 drives past all 32 lifts and through the wrecks, then
   a fight of 16 bots. Keep every line that starts with `ARENATEST` up to `RESULT`, and every red error. In a `change` line "off their
   site" has to be 0. A `STUCK` line is important: its `touches` says what is in the way. Take a picture there.
5. **The frame rate, only when this session was told that it has the PC alone.** The window in 1920 x 1080 and in front, highest graphics
   (`settings().Rendering.QualityLevel = Enum.QualityLevel.Level21`), the 16 bots fight on. On the server:
   `workspace:SetAttribute("ArenaSpeed", "Bot1 look:near look:pad20 look:heap 5 giant look:air2")`. It takes about 8 minutes and prints lines with
   `SPEED`. Don't touch the PC meanwhile. Wait for `SPEED done`. Then write down: the FPS and the slowest 1% of every view with `everything`, the
   thousands of triangles, the memory in all of the player's side and of the server from the lines, the memory of the Studio process, and
   the free memory of Windows. **The limit: 55 FPS or more, slowest 1% under 30 ms.**
   If a view misses it: `workspace.SoloYard.Arena.Layout.Slot05.ModelStreamingMode = Enum.ModelStreamingMode.Default` on the server doesn't work
   in Play, so instead measure once more with the cars gone: `workspace.SoloYard.Arena.Layout.Slot05:Destroy()`, then the same views.
   Report both, change nothing else.
6. `workspace:SetAttribute("ArenaStop", true)` on the server. **The places that the critic saw as drawings,** each with a pilot and a
   mech: `workspace:SetAttribute("ArenaView", "crit:near")`, wait 12 seconds, picture, 1600 wide, `shots2/near.jpg`. The same for `pad27`,
   `pad12`, `pad7`, `pad20`, `pad3`, `back`, `edge`, `heap`, `antennas_up`, `robot_wreck`, `air`, and then with other wrecks `refinery_in`,
   `tank_farm`, `harbor_in`, `building_site_up`, `crushed_cars_in`, `container_yard_in`, `town_in`, `quarry_in`, `train_wreck_in`,
   `power_plant_in`. Don't move a camera to make a picture prettier. Only if a pilot, a mech or the camera is inside of something, move that
   one in `play/critic.luau` and say so.
7. The lowest graphics: `settings().Rendering.QualityLevel = Enum.QualityLevel.Level01`, pictures of `crit:near`, `crit:pad20`, `crit:edge` and
   `crit:back` as `level1-<name>.jpg`. The far backdrop has to show there: hills, wrecks and the stadium in the distance, no hole where the
   real ones end, and no second copy that sticks out of the real ones. Then the highest again.
8. Push the pictures and all lines (`shots2/log.txt`) to the branch you may push to, without the .rbxl files. Close the window, check that the
   plugin is out of the Plugins folder. Report: the seconds of the build, which drives failed and why, the numbers of step 5, what looks
   wrong in plain words, and that the window is closed.
