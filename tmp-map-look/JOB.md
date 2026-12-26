# See the seven new maps in Studio, second round, before anything gets uploaded

About 60 minutes, in one window of your own, with a local file. **Justin wants the work on this PC done quickly, so leave out everything
that isn't written here.** Never the shared place (125952188173765), never publish, no upload, no screen recording, nothing that needs a
click from Justin, and don't take their mouse or keys. Don't save the file. Before you open the window: mouse and keys quiet for 3 minutes, at
least 20 GB free on C, at least 17 GB of memory free, at most one other Studio window, and nobody measures a frame rate right now. If one of
them isn't so, open nothing and report the numbers. Never touch another window. If a script fails, fix that line in your copy, say what you
changed and go on.

1. A fresh folder. Copy the first arena's test file to `map-look-3.rbxl` in it and never change the original:
   `C:\Users\justi\AppData\Local\Temp\claude\s\958771062813\scratchpad\arena12\new-arena-test-12.rbxl` (47.6 MB). Never press Play in it.
2. **Meanwhile the last kits are still being tested.** `git fetch origin tmp/map-look` every 30 seconds until the branch has the file
   `tmp-map-look/READY` (at the latest about 10 minutes after you started, otherwise report). Then `git archive` the folder `tmp-map-look`.
   Put all eight `MapLook_*.rbxmx` into the Plugins folder and open `map-look-3.rbxl` with the highest graphics quality
   (`settings().Rendering.EditQualityLevel = Enum.QualityLevel.Level21`). Output shows `MAPLOOK <name> is there and waits` eight times. If
   not, `workspace:GetAttribute("ArenaTrial")` has to be true.
3. `workspace:SetAttribute("MapLook", "shared build")`, once, 1 to 5 minutes. Wait for `MAPLOOK OK shared build`.
4. For each map: `workspace:SetAttribute("MapLook", "<map> build")`. Wait for a line that starts with `MAPLOOK OK` or `MAPLOOK WRONG`, up to
   10 minutes. Keep every `MAPLOOK` line and the line `ground against the map`. **If it ends with `WRONG`, report its lines at once and go on
   with the next map.** Note the memory of the Studio process.
5. The pictures, all eleven in a row by one script of yours: `workspace:SetAttribute("MapLook", "<map> view <name>")`, wait for `MAPLOOK OK`,
   then 1 more second, then a picture of the view, 1600 x 900, `shots2/<map>-<name>.jpg`, without panels, selection boxes or grid. In this
   order: `air`, `hero`, `place`, `lift4`, `lift8`, `lift12`, `lift16`, `lift20`, `lift24`, `lift28`, `lift0`. Look at each one while the next
   map builds: anything white, black, floating, a checkerboard, a missing mesh or a mech in the ground gets reported. Don't move a camera to
   make a picture prettier. Only if it is inside of something, move it and say by how much.
6. Push the pictures and the lines (`shots2/<map>-log.txt`) to the branch you may push to after each map, while the next one builds. The
   order: `dry_dock`, `glacier`, `crevasse`, `caldera`, `slag_works`, `fairground`, `watch_hill`. Before each one: at least 4 GB of memory
   free, or stop there and report.
7. After the last picture **close the window at once** without saving and take the plugins out of the Plugins folder.
8. Clean up: once everything is pushed, delete what this job made on the PC itself: `map-look-3.rbxl`, the plugins and the unpacked branch.
   Leave every file from earlier jobs and of other threads alone. Report that the window is closed, and how much space is free on C and D.
