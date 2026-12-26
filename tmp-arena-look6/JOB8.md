# See the sixth rework of the first arena in Roblox, before anything is uploaded

About 20 minutes, as quickly as you can (Justin wants the work on this PC done soon), in a window of your own, with a local file. Never the shared place
(125952188173765), never publish, no uploads, no screen recording, no question to Justin and nothing that needs a click from Justin. Never touch a window of another
thread or of Justin (RoomNoita is another game of theirs). Before you open the window: mouse and keys quiet for 3 minutes, at least 20 GB free on C, at least 17 GB of
memory free, at most one other Studio window. If a script fails, fix that line in your copy, say what you changed and go on.

What is new: free-standing rocks and cliffs built from beds and blocks, calmer crushed cars without flat pictures of cars inside, large areas of different ground with four times as many plants,
larger groups at the lifts that stand in a trampled yard, rocks for cover near every lift, houses that break instead of bending, a crowd with people one can make out, darker lifts, signs in twelve colors with an icon,
longer shadows and less haze far away. The plugin builds all of it in Studio's
memory, only in Edit. It is **not** saved with the file and doesn't show in Play, so all pictures come from Edit in one session.

1. `git fetch origin tmp/arena-look`, `git archive` the folder `tmp-arena-look6` into a fresh folder. Copy the newest test place that you kept (`new-arena-look-*.rbxl` or `new-arena-test-12.rbxl`)
   to `new-arena-look-8.rbxl` in a folder of your scratchpad, and work only on this copy. Its Workspace needs the attribute `ArenaTrial`, which it has from last time.
2. Put `tmp-arena-look6/ArenaLook.rbxmx` into the Plugins folder (take an older ArenaLook out first) and open the copy, at the highest graphics
   (`settings().Rendering.EditQualityLevel = Enum.QualityLevel.Level21`). Output shows `ALOOK is there and waits`.
3. `workspace:SetAttribute("ArenaLook", "build")`. It took 8 minutes last time. Wait for `ALOOK OK build` (this build has more meshes, so up to 12 minutes is fine). On `ALOOK WRONG` report all of its lines at once.
   Note the memory of Studio, and the lines about cars, lifts, screens, crowd and `groups lie on the ways to the places`.
4. **All views,** one after the other: `"view <name>"`, wait for `ALOOK OK view <name>`, 3 more seconds, a picture 1600 x 900, `shots8/<name>.jpg`: hero, crushed_cars_in, town_in,
   edge, heap, pad7, pad12, pad20, pad3, pad27, near, back, air, air2, antennas_up, robot_wreck, refinery_in, tank_farm, harbor_in, building_site_up, container_yard_in, quarry_in,
   train_wreck_in, power_plant_in. No panels, no selection boxes and no grid in the pictures. Keep the mouse pointer outside of the 3D view. Your picture tool leaves out signs that are always on top,
   so the plugin puts a copy of each in front of the camera by itself (`signs have a copy`); you don't have to do that by hand.
   Don't move a camera to make a picture prettier. Only if the camera, the mech or the pilot is inside of something, move that one in `critic` in your copy, and say so with the numbers.
   **Push the first eight pictures as soon as you have them** and send a line, then the rest. Each view also prints `ALOOK speed ...`: these lines go into the log. Report the three slowest views.
   Look at each one yourself: anything white, black, floating, a checkerboard, a missing mesh or a mech in the ground gets reported.
5. `"level 1"`, then pictures of `near`, `pad20`, `crushed_cars_in` and `heap` as `shots8/level1-<name>.jpg`, then `"level 21"`. The far backdrop isn't in this build, so holes far away are fine.
6. Push `shots8` with `shots8/log.txt` (every line that starts with `ALOOK`, and red errors) to the branch you may push to, without the .rbxl. Report what looks wrong in plain words, the seconds of the build and the memory.
   **Then leave the window open and wait up to 12 minutes** for a small correction from me (colors or light, tried in the same window). If nothing comes, or I say so, go on with 7.
7. **Close the window** without saving, take the plugin out of the Plugins folder.
8. **Clean up after yourself** (Justin's rule for every job on this PC): delete the temporary files that this job made: the archive's folder, the plugin, `new-arena-look-8.rbxl` and its
   lock file, helper scripts and copies of pictures. Keep only backups and the newest test place. Leave files of earlier jobs and of other threads alone. Report how much you deleted and what is free on C.
