# See the seven new maps in Studio, seventh round, before anything gets uploaded

About 50 minutes, in one window of your own, with a local file. **Justin wants the work on this PC done quickly, so leave out everything
that isn't written here.** Never the shared place (125952188173765), never publish, no upload, no screen recording, nothing that needs a
click from Justin, and don't take their mouse or keys. Don't save the file. Before you open the window: mouse and keys quiet for 3 minutes, at
least 20 GB free on C, at least 17 GB of memory free, at most one other Studio window, and nobody measures a frame rate or records right
now. If one of them isn't so, open nothing, look again every 3 minutes for up to 30 minutes, and report the numbers if it stays so. Also wait for the file
`tmp-map-look/READY8` on `tmp/map-look` (fetch every minute): it says that all eight packages are the newest. Copy the test file in the meantime.
Never touch another window. If a script fails, fix that line in your copy, say what you changed and go on.

What is new: every map has the colors of the pictures that Justin approved again (rose Dry Dock, lavender Old Fairground, gray and lime Slag Works, teal
Crevasse), and its landmark was rebuilt after them. Boulders should stand on the ground now, no stones in straight rows, no white lakes from the air
(water and acid use a new material `ArenaPool`), and Slag Works has three geysers with drops. Look at exactly these things, and say in one line for each map
what the ground's main color is. In the last window the seven maps and their pictures took 57 minutes.

1. A fresh folder. Copy the first arena's test file to `map-look-8.rbxl` in it and never change the original:
   `C:\Users\justi\AppData\Local\Temp\claude\s\958771062813\scratchpad\arena12\new-arena-test-12.rbxl` (47.6 MB; if that one is gone, the newest test
   place of the first arena that was kept, such as `new-arena-look-*.rbxl`). Never press Play in it.
2. `git fetch origin tmp/map-look`, then `git archive` the folder `tmp-map-look`. Take older `MapLook_*.rbxmx` out of the Plugins folder, put all eight
   new ones in, and open `map-look-8.rbxl` with the highest graphics quality (`settings().Rendering.EditQualityLevel = Enum.QualityLevel.Level21`).
   Output shows `MAPLOOK <name> is there and waits` eight times. If not, `workspace:GetAttribute("ArenaTrial")` has to be true. Switch the setting "Show Hover Over" off.
3. `workspace:SetAttribute("MapLook", "shared build")`, once, 1 to 5 minutes. Wait for `MAPLOOK OK shared build`.
4. For each map: `workspace:SetAttribute("MapLook", "<map> build")`. Wait for a line that starts with `MAPLOOK OK` or `MAPLOOK WRONG`, up to
   12 minutes. Keep every `MAPLOOK` line, the line `ground against the map` and every line that starts with `no ground at`. **If it ends with `WRONG`, report its lines at once and go on
   with the next map.** Note the memory of the Studio process.
5. The pictures, all eleven in a row by one script of yours: `workspace:SetAttribute("MapLook", "<map> view <name>")`, wait for `MAPLOOK OK`,
   then 1 more second, then a picture of the view, 1600 x 900, `shots7/<map>-<name>.jpg`, without panels, selection boxes or grid. In this
   order: `air`, `hero`, `place`, `lift4`, `lift8`, `lift12`, `lift16`, `lift20`, `lift24`, `lift28`, `lift0`. Look at each one while the next
   map builds: anything white, black, floating, a checkerboard, a missing mesh or a mech in the ground gets reported. Don't move a camera to
   make a picture prettier. Only if it is inside of something, move it and say by how much.
6. Push the pictures and the lines (`shots7/<map>-log.txt`) to the branch you may push to after each map, while the next one builds. The
   order: `slag_works`, `dry_dock`, `fairground`, `crevasse`, `glacier`, `caldera`, `watch_hill`. Before each one: at least 4 GB of memory
   free, or stop there and report.
7. After the last map's pictures **close the window at once** without saving, take the plugins out of the Plugins folder, put "Show Hover Over" and the edit quality back as they were, and push the
   file `tmp-map-look/CLOSED8` (one line: the time, and how many Studio windows are open on the PC). Other threads wait for it.
8. Clean up: once everything is pushed, delete what this job made on the PC itself: `map-look-8.rbxl`, the plugins and the unpacked branch.
   Leave every file from earlier jobs and of other threads alone. Report how much space is free on C and D.
