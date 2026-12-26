# See the seven new maps in Studio, fifth round, before anything gets uploaded

About 50 minutes, in one window of your own, with a local file. **Justin wants the work on this PC done quickly, so leave out everything
that isn't written here.** Never the shared place (125952188173765), never publish, no upload, no screen recording, nothing that needs a
click from Justin, and don't take their mouse or keys. Don't save the file. Before you open the window: mouse and keys quiet for 3 minutes, at
least 20 GB free on C, at least 17 GB of memory free, at most one other Studio window, and nobody measures a frame rate or records right
now. If one of them isn't so, open nothing, look again every 3 minutes for up to 30 minutes, and report the numbers if it stays so. Also wait for the file
`tmp-map-look/READY6` on `tmp/map-look` (fetch every minute): it says that all eight packages are the newest. Copy the test file in the meantime.
Never touch another window. If a script fails, fix that line in your copy, say what you changed and go on.

What is new: every map was reworked after the last pictures: ground, rocks, landmarks, towns, dead mechs and the cameras. In the last window the build of
seven maps and their 77 pictures took 57 minutes. The plugin itself puts a copy of each name sign in front of the camera.

1. A fresh folder. Copy the first arena's test file to `map-look-6.rbxl` in it and never change the original:
   `C:\Users\justi\AppData\Local\Temp\claude\s\958771062813\scratchpad\arena12\new-arena-test-12.rbxl` (47.6 MB; if that one is gone, the newest test
   place of the first arena that was kept, such as `new-arena-look-*.rbxl`). Never press Play in it.
2. `git fetch origin tmp/map-look`, then `git archive` the folder `tmp-map-look`. Take older `MapLook_*.rbxmx` out of the Plugins folder, put all eight
   new ones in, and open `map-look-6.rbxl` with the highest graphics quality (`settings().Rendering.EditQualityLevel = Enum.QualityLevel.Level21`).
   Output shows `MAPLOOK <name> is there and waits` eight times. If not, `workspace:GetAttribute("ArenaTrial")` has to be true. Switch the setting "Show Hover Over" off.
3. `workspace:SetAttribute("MapLook", "shared build")`, once, 1 to 5 minutes. Wait for `MAPLOOK OK shared build`.
4. For each map: `workspace:SetAttribute("MapLook", "<map> build")`. Wait for a line that starts with `MAPLOOK OK` or `MAPLOOK WRONG`, up to
   12 minutes. Keep every `MAPLOOK` line and the line `ground against the map`. **If it ends with `WRONG`, report its lines at once and go on
   with the next map.** Note the memory of the Studio process.
5. The pictures, all eleven in a row by one script of yours: `workspace:SetAttribute("MapLook", "<map> view <name>")`, wait for `MAPLOOK OK`,
   then 1 more second, then a picture of the view, 1600 x 900, `shots5/<map>-<name>.jpg`, without panels, selection boxes or grid. In this
   order: `air`, `hero`, `place`, `lift4`, `lift8`, `lift12`, `lift16`, `lift20`, `lift24`, `lift28`, `lift0`. Look at each one while the next
   map builds: anything white, black, floating, a checkerboard, a missing mesh or a mech in the ground gets reported. Don't move a camera to
   make a picture prettier. Only if it is inside of something, move it and say by how much.
6. Push the pictures and the lines (`shots5/<map>-log.txt`) to the branch you may push to after each map, while the next one builds. The
   order: `fairground`, `watch_hill`, `slag_works`, `glacier`, `crevasse`, `dry_dock`, `caldera`. Before each one: at least 4 GB of memory
   free, or stop there and report.
7. After the last map's pictures, in the same window, about 3 minutes: run `tmp-map-look/Trial6.luau` once (it writes three hills and four patches of
   ground 40,000 studs away from the arena, for a question about the ground). Wait for `TRIAL done`, then set `workspace:SetAttribute("Trial6View", ...)` to `far`,
   `near`, `edges`, `low`, `poolsnorth`, `poolssouth`, `poolseast`, `poolswest`, `geysernear` and `geyserfar`, wait 4 seconds each time (the far ground loads late), and take a picture of each, 1600 x 900: `shots5/trial-<name>.jpg`. Then set
   `Trial6View` to `rock` once, and take the last map's views `air`, `hero`, `lift4`, `lift8`, `lift16`, `lift20`, `lift28` again as in step 5, as `shots5/trial-rock-<name>.jpg`. Push them with all
   `TRIAL` lines in `shots5/trial-log.txt`. If the script stops with a mistake that isn't quickly fixed, leave it out.
8. After that **close the window at once** without saving, take the plugins out of the Plugins folder, put "Show Hover Over" and the edit quality back as they were, and push the
   file `tmp-map-look/CLOSED6` (one line: the time, and how many Studio windows are open on the PC). Other threads wait for it.
9. Clean up: once everything is pushed, delete what this job made on the PC itself: `map-look-6.rbxl`, the plugins and the unpacked branch.
   Leave every file from earlier jobs and of other threads alone. Report how much space is free on C and D.
