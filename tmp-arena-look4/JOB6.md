# See the fourth rework of the first arena in Roblox, before anything is uploaded

About 30 minutes, as quickly as you can (Justin wants the work on this PC done soon), in a window of your own, with a local file. Never the shared place (125952188173765), never publish, no uploads, no
screen recording, no question to Justin and nothing that needs a click from Justin. Never touch a window of another thread or of Justin
(RoomNoita is another game of theirs). Before you open the window: mouse and keys quiet for 3 minutes, at least 20 GB free on C, at least
17 GB of memory free, at most one other Studio window. If a script fails, fix that line in your copy, say what you changed and go on.

What is new: crushed cars with round bodies, windows and wheels; real joints on the fallen giant; closed cliffs of large blocks; darker sand with a second, red
ground and plants in patches; lights over the places with a name plate each; people that can be told apart in the stands; more at the tank farm, the power plant, the town
and the harbor; a darker, bluer shade and more haze. The plugin builds all of it in Studio's memory, only in Edit. It is **not** saved with the file and doesn't
show in Play, so all pictures come from Edit in one session.

1. `git fetch origin tmp/arena-look`, `git archive` the folder `tmp-arena-look4` into a fresh folder. Copy the newest test place that you kept (`new-arena-look-5.rbxl`, `new-arena-look-4.rbxl`
   or `new-arena-test-12.rbxl`, whichever is there) to `new-arena-look-6.rbxl` in a folder of your scratchpad, and work only on this copy. Its Workspace needs
   the attribute `ArenaTrial`, which it has from last time.
2. Put `tmp-arena-look4/ArenaLook.rbxmx` into the Plugins folder (take an older ArenaLook out first) and open the copy, at the highest graphics
   (`settings().Rendering.EditQualityLevel = Enum.QualityLevel.Level21`). Output shows `ALOOK is there and waits`.
3. `workspace:SetAttribute("ArenaLook", "build")`. It took 8 minutes last time and may take 14 now. Wait for `ALOOK OK build`. On `ALOOK WRONG` report all of its
   lines at once. Note the memory of Studio, the lines about the screens and the crowd, and the line `the sun stands toward`:
   it should be about 0.51, 0.77, -0.40. If its third number is positive or its first negative, stop and report that at once.
   Then check the crowd first: `"view edge"`, a picture `shots6/crowd-new.jpg`, `"crowd old"`, wait 3 seconds, a picture `shots6/crowd-old.jpg`, `"crowd new"`. A picture from
   memory may have no smaller versions for far away, so it can flicker or look like noise. If the new one looks noisier than the old one, say so. It stays on "new" for the views.
4. **All views,** one after the other: `"view <name>"`, wait for `ALOOK OK view <name>`, 3 more seconds, a picture 1600 x 900,
   `shots6/<name>.jpg`: hero, edge, heap, pad7, pad20, antennas_up, robot_wreck, pad3, pad27, near, pad12, back, air, air2, refinery_in, tank_farm,
   harbor_in, building_site_up, crushed_cars_in, container_yard_in, town_in, quarry_in, train_wreck_in, power_plant_in. No panels, no selection
   boxes and no grid in the pictures. Keep the mouse pointer outside of the 3D view, because Studio draws a thin white outline around what is under it. Don't move a camera to make a picture prettier. Only if the camera, the mech or the pilot is inside of
   something, move that one in `critic` in your copy, and say so with the numbers.
   Each view also prints `ALOOK speed ...` (frames a second, times, draw calls and triangles), measured while nothing else is asked of Studio. These
   lines go into the log. Report the three slowest views. Nothing has to be fast here, it's only a first idea.
   Look at each one yourself: anything white, black, floating, a checkerboard, a missing mesh or a mech in the ground gets reported.
5. Two other lights: `"sky 2"` (the light of last time) and `"sky 3"` (a stronger sun), with pictures of `hero`, `air` and `pad20` each (the view has to be set again after the sky) as
   `shots6/sky2-<name>.jpg` and `shots6/sky3-<name>.jpg`, then `"sky 1"`.
6. `"level 1"`, then pictures of `near`, `pad20`, `edge` and `heap` as `shots6/level1-<name>.jpg`, then `"level 21"`. The far backdrop isn't in this
   build, so holes far away are fine. The question is whether the rocks and walls keep their shape.
7. **Close the window** without saving, take the plugin out of the Plugins folder, and push `shots6` with `shots6/log.txt` (every line that starts with `ALOOK`, and red errors) to the branch you may
   push to, without the .rbxl. Report: what looks wrong in plain words, the seconds of the build, the memory. Push the pictures first and the
   clean-up after that, so that nobody waits for it.
8. **Clean up after yourself** (Justin's rule for every job on this PC): once the pictures and the log are pushed, delete the temporary files that this
   job made: the archive's folder, the plugin, `new-arena-look-6.rbxl` and its lock file, helper scripts and copies of pictures. Keep only
   backups and the newest test place. Leave files of earlier jobs and of other threads alone. Report how much you deleted and what is free on C.
