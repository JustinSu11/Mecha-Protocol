# Ten pictures of the first arena with the shared fixes in it, before anything is uploaded

About 20 minutes in a window of your own, with a local file. Never the shared place (125952188173765), never publish, no uploads, no screen
recording, no question to Justin and nothing that needs a click from Justin. Never touch a window of another thread or of Justin (RoomNoita is
another game of theirs). Before you open the window: mouse and keys quiet for 3 minutes, at least 20 GB free on C, at least 17 GB of memory free,
at most one other Studio window. If Justin is using the PC, wait up to 20 minutes, then stop and report that. If a script fails, fix that line in
your copy, say what you changed and go on.

What is new since the last job: broken stone instead of round lumps at the feet of the free-standing rocks, softer borders between kinds of ground,
dustier crushed cars, low hills and a wider plain behind the stadium, other sand on each lift, no straight rows of stones around the pilot. The plugin
builds all of it in Studio's memory, only in Edit. It is **not** saved with the file.

1. `git fetch origin tmp/arena-look`, `git archive` the folder `tmp-arena-look7` into a fresh folder. Copy the newest test place that you kept
   to `new-arena-look-9.rbxl` in a folder of your scratchpad, and work only on this copy. Its Workspace needs the attribute `ArenaTrial`, which it has from last time.
2. Put `tmp-arena-look7/ArenaLook.rbxmx` into the Plugins folder (take an older ArenaLook out first) and open the copy, at the highest graphics
   (`settings().Rendering.EditQualityLevel = Enum.QualityLevel.Level21`). Output shows `ALOOK is there and waits`.
3. `workspace:SetAttribute("ArenaLook", "build")`. It took 440 seconds last time. Wait for `ALOOK OK build`. On `ALOOK WRONG` report all of its lines at once.
4. One after the other: `"view <name>"`, wait for `ALOOK OK view <name>`, 3 more seconds, a picture 1600 x 900, `shots9/<name>.jpg`: train_wreck_in, pad20, harbor_in,
   town_in, antennas_up, crushed_cars_in, heap, hero, air2, edge. No panels, no selection boxes and no grid in the pictures, the mouse pointer outside of the 3D view.
   Don't move a camera. Look at each picture yourself: anything white, black, floating, a missing mesh or a mech in the ground gets reported.
5. Push `shots9` with `shots9/log.txt` (every line that starts with `ALOOK`, and red errors) to the branch you may push to, without the .rbxl. Report the seconds of the
   build, the memory, the three slowest views and what looks wrong, in plain words.
6. **Close the window** without saving, take the plugin out of the Plugins folder.
7. **Clean up after yourself**: delete the temporary files that this job made (the archive's folder, the plugin, `new-arena-look-9.rbxl` and its lock file, helper
   scripts, copies of pictures). Keep only backups and the newest test place. Leave files of earlier jobs and of other threads alone. Report what is free on C.
