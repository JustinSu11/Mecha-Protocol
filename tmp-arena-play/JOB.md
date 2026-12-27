# The first arena with its uploaded models: pictures and one test drive in a local copy

About 90 minutes, in a window of your own, with a local file. Never the shared place (125952188173765), never publish, no uploads, no screen
recording, no question to Justin and nothing that needs a click from Justin. Never touch a window of another thread or of Justin (RoomNoita is
another game of theirs). Before you open the window: mouse and keys quiet for 3 minutes, at least 20 GB free on C, at least 17 GB of memory free,
at most one other Studio window. If a script fails, fix that line in your copy, say what you changed and go on.

Justin approved this arena from pictures. This is the look at the real one, with the uploaded models, before it is saved in the shared place.
What differs from the pictures: broken stone at the feet of the free-standing rocks, softer borders between kinds of ground, dustier crushed cars,
low hills behind the stadium, other sand on each lift, no straight rows of stones around the pilot.

1. **Without Studio:** a fresh folder, `git fetch origin tmp/arena-look tmp/arena-place`, `git archive` the folder `tmp-arena-play` of the first and all of
   the second. Build the code of `tmp/arena-place` with `rojo build default.project.json -o <code.rbxl>`. In `tmp-arena-play/`:
   `lune run trial.luau <the copy of the game's place that you used for new-arena-test-12> <code.rbxl> <new-arena-test-13.rbxl>`. Keep what it prints.
2. Put `tmp-arena-place/ArenaPlace.rbxmx` into the Plugins folder and open `new-arena-test-13.rbxl`, highest graphics
   (`settings().Rendering.EditQualityLevel = Enum.QualityLevel.Level21`). Output shows `ARENA plugin is there and waits`. In Edit:
   `workspace:SetAttribute("MechaArena", "build")`, about 15 minutes. Wait for `ARENA OK, build, <s> s`. Keep every line that starts with `ARENA`, the seconds,
   and the memory of Studio. On `ARENA WRONG` report all of its lines at once and stop there.
   **Save the file on the disk**, then `workspace:SetAttribute("MechaArena", "done")`, wait for `ARENA OK, done`, save again, and take the plugin out of the
   Plugins folder.
3. Press Play. The test runs by itself: the change of wrecks (`change` lines), 16 drives past all 32 lifts and through the wrecks with small mechs and the
   biggest ones, then a fight of 16 bots. Keep every line that starts with `ARENATEST` up to `RESULT`, and every red error. In a `change` line "off their site"
   has to be 0. A `STUCK` line is important: its `touches` says what is in the way. Take a picture there.
4. `workspace:SetAttribute("ArenaStop", true)` on the server. **Ten pictures,** 1600 x 900: `workspace:SetAttribute("ArenaView", "crit:train_wreck_in")`, wait 12
   seconds, `play13/train_wreck_in.jpg`. The same for `pad20`, `harbor_in`, `town_in`, `antennas_up`, `crushed_cars_in`, `heap`, `hero`, `air2`, `quarry_in`. No panels, no
   selection boxes. **Push these ten right away** and send a line. Look at each: anything white, black, floating, a checkerboard, a missing mesh, a mech in
   the ground? In `quarry_in`: does a pipeline run right at the mech's foot, and can the mech walk over it?
5. **The lowest graphics:** `settings().Rendering.QualityLevel = Enum.QualityLevel.Level01`, then `pad20`, `town_in` and `quarry_in` as `play13/level1-<name>.jpg`. The far
   backdrop has to show there: ground, rocks, wrecks and the stadium in the distance, no hole where the real ones end. Does the ground change its brightness or
   its color at that border? Then the highest again.
6. `workspace:SetAttribute("ArenaCrush", "town")`: pictures 6 seconds after the start, in the middle of the walk, and after the line `crushed:`.
6b. **Two finds to look into, after the drives and before the frame rate, about 10 minutes, same window:**
   - Still in Play, lowest graphics (`QualityLevel.Level01`), `ArenaView` = `crit:pad20`. There a black patch lay on the ground in front of the lift. Wait 40 seconds, then
     `play13/dark-1.jpg`. Then on the client: `for _, p in workspace.SoloYard.Arena:GetDescendants() do if p.Name == "FarGround" then p.CFrame -= Vector3.new(0, 3000, 0) end end`,
     wait 5 seconds, `play13/dark-2.jpg` (is the patch still there without the far ground?). Then the same line with `+=`, wait 5 seconds, `play13/dark-3.jpg`. Then the same
     lowest graphics from `crit:pad3`, `crit:pad12` and `crit:pad27`, 15 seconds each: `play13/dark-pad3.jpg`, `dark-pad12.jpg`, `dark-pad27.jpg`. Highest graphics again.
   - Stop Play. In Edit, run `tmp-arena-play/foot.luau` in the command bar. It has to print `ARENAFOOT 30 of 30`. It gives the far hills a foot, because one hung in the air.
     Then run `tmp-arena-play/cars.luau` there too (the stacks of cars came out far darker than in the picture that was approved: 84 on average, it was 121). It prints
     `ARENACARS`. **Save the file.** Then Play, highest graphics, stop the drives (`ArenaStop`), and take `crit:air2`, `crit:town_in` and `crit:antennas_up` as `play13/foot-<name>.jpg`,
     and `crit:crushed_cars_in` and `crit:heap` as `play13/cars-<name>.jpg`. Then once more with the old color: on the server, the same script with
     `HOLLOW = Color3.fromRGB(42, 34, 27)`, `play13/cars-old-color.jpg` from `crit:crushed_cars_in`. The file keeps the new color, the frame rate is measured with it.
   - In step 8, in the first match, once with the lowest graphics: your own mech from behind and one enemy about 200 studs away, `play13/level1-own-mech.jpg`. Does your own
     mech show?
7. **The frame rate, only once I have told you that this session has the PC alone.** The window in 1920 x 1080 and in front, highest graphics, the bots fight
   again (stop and start Play). On the server: `workspace:SetAttribute("ArenaSpeed", "Bot1 look:near look:pad20 look:heap look:crushed_cars_in look:air2")`. Wait for
   `SPEED done`. Write down the FPS and the slowest 1% of every view, the triangles, the memory of Studio and what is free in Windows.
   **The limit: 55 FPS or more, slowest 1% under 30 ms.**
7b. **The biggest mechs once more, about 12 minutes, after the frame rate, same window:** stop Play. In Edit, run `tmp-arena-play/boulders.luau` in the command bar. It makes the
   66 loose boulders half as large, because two of the biggest mechs got stuck on one of them. It has to print `66 of 66` and `only four tours: true`. Then `hills.luau` (`ARENAHILLS`,
   the hills with a thin neck become buttes) and `cores.luau` (`ARENACORES`, the metal behind the cars in its own color). **Save the file.** Press Play. While the giants drive:
   `crit:air2` as `play13/hills-air2.jpg`, `crit:crushed_cars_in` as `play13/cores-crushed_cars_in.jpg`, `crit:heap` as `play13/cores-heap.jpg`. In the test:
   the change of wrecks, then only the giants' tours 9, 10, 11 and 13, then the fight. Keep the `STUCK`, `MET`, `PASS` and `FAIL` lines. A picture of the boulder at
   -783, 3569 from the middle, beside lift 20: `play13/boulder-small.jpg`. Step 8 uses this file.
8. **The game itself, two matches in a row.** Close the window. `lune run clean.luau <new-arena-test-13.rbxl> <everything-arena-2.rbxl>` makes a copy without this test, in which
   the game starts by itself. Open it, highest graphics, set `workspace:SetAttribute("Bracket", "Rookie")` in Edit so that bots join, and press Play.
   - `play13/yard-first-minute.jpg`: the yard by the hangar in the first minute. The skies are darker in the shade now and the sun stands elsewhere: is everything well lit?
     Loose stones around the pilot: do they lie flat on the ground, and none in the hangar, on a lift or on the yard's floor?
   - Press FIGHT, take the lift up. `play13/signs-1.jpg`: the signs over the ten places, each with its icon, its name and the color of its place. Write down the
     names and colors that you see, and the names of the models in `SoloYard.Arena.Layout`.
   - Let the match end, stay on the server, and go into the next one. `play13/signs-2.jpg` and the same list. Here the places came while the player was already there:
     every sign needs the right name and color again, none may be left from the match before, and none may be missing.
   - **The signs on the PC, 1 minute:** in the arena, turn the view slowly once around, then aim up at a flyer or the sky. Signs move to a free spot without flickering and
     stay off the crosshair, the weapons, the scores and the kill list. A sign without a free spot goes away, its light stays.
   - `play13/yard-after-match.jpg`: the yard after a match, light and stones once more.
   - **The signs on two phones, 3 minutes:** stop Play. In the device emulator pick an iPhone 14 held sideways, then Play, a mech with three kinds of weapons, into a match, and look
     toward two or three places: `play13/signs-iphone14.jpg`. The same with a Galaxy A06: `play13/signs-a06.jpg`. No sign may lie behind a weapon, the scores, the kill
     list or a button. Then the emulator off again.
   - Every red error.
9. Push `play13` with `play13/log.txt` (every `ARENA`, `ARENATEST`, `SPEED` line, and red errors) to the branch you may push to, without the .rbxl. Report in plain words what
   looks wrong and what got stuck.
10. Close the window. **Keep `new-arena-test-13.rbxl` and `everything-arena-2.rbxl`**, they are now the newest test places. Delete the other temporary files that this job made
   (the archive's folder, the code file, helper scripts, copies of pictures). Leave files of earlier jobs and of other threads alone. Report what is free on C.
