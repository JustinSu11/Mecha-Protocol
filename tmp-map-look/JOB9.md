# See the seven new maps in Studio, eighth round, before anything gets uploaded

About 60 minutes, in one window of your own, with a local file. **Justin wants the work on this PC done quickly, so leave out everything
that isn't written here.** Never the shared place (125952188173765), never publish, no upload, no screen recording, nothing that needs a
click from Justin, and don't take their mouse or keys. Don't save the file. Before you open the window: mouse and keys quiet for 3 minutes, at
least 20 GB free on C, at least 17 GB of memory free, at most one other Studio window, and nobody measures a frame rate or records right
now. If one of them isn't so, open nothing, look again every 3 minutes for up to 30 minutes, and report the numbers if it stays so. Also wait for the file
`tmp-map-look/READY9` on `tmp/map-look` (fetch every minute): it says that all packages are the newest. Copy the test file in the meantime.
Never touch another window. If a script fails, fix that line in your copy, say what you changed and go on.

What is new: glowing acid and lava have a dark crust with light in its gaps, rock and boulders are made of layers of color, and on each map the landmark, plants
and ground were redone. Watch Hill's build stopped at a stone without ground last time and has to go through now. In the last window the maps and their
pictures took about an hour.

1. A fresh folder. Copy the first arena's test file to `map-look-9.rbxl` in it and never change the original:
   `C:\Users\justi\AppData\Local\Temp\claude\s\958771062813\scratchpad\arena12\new-arena-test-12.rbxl` (47.6 MB; if that one is gone, the newest test
   place of the first arena that was kept, such as `new-arena-look-*.rbxl`). Never press Play in it.
2. `git fetch origin tmp/map-look`, then `git archive` the folder `tmp-map-look`. Take older `MapLook_*.rbxmx` and `MapTrial.rbxmx` out of the Plugins folder,
   put all nine new `MapLook_*.rbxmx` and `MapTrial.rbxmx` in, and open `map-look-9.rbxl` with the highest graphics quality
   (`settings().Rendering.EditQualityLevel = Enum.QualityLevel.Level21`). Output shows `MAPLOOK <name> is there and waits` eight times and
   `TRIAL is there and waits` once. If not, `workspace:GetAttribute("ArenaTrial")` has to be true. Switch the setting "Show Hover Over" off.
3. `workspace:SetAttribute("MapLook", "shared build")`, once, 1 to 5 minutes. Wait for `MAPLOOK OK shared build`.
4. For each map: `workspace:SetAttribute("MapLook", "<map> build")`. Wait for a line that starts with `MAPLOOK OK` or `MAPLOOK WRONG`, up to
   12 minutes. Keep every `MAPLOOK` line, the line `ground against the map` and every line that starts with `no ground at`. **If it ends with `WRONG`, report its lines at once and go on
   with the next map.** Note the memory of the Studio process.
5. The pictures, all eleven in a row by one script of yours: `workspace:SetAttribute("MapLook", "<map> view <name>")`, wait for `MAPLOOK OK`,
   then 1 more second, then a picture of the view, 1600 x 900, `shots8/<map>-<name>.jpg`, without panels, selection boxes or grid. In this
   order: `air`, `hero`, `place`, `lift4`, `lift8`, `lift12`, `lift16`, `lift20`, `lift24`, `lift28`, `lift0`. Look at each one while the next
   map builds: anything white, black, floating, a checkerboard, a missing mesh or a mech in the ground gets reported. Don't move a camera to
   make a picture prettier. Only if it is inside of something, move it and say by how much.
   **Then six more for the haze,** 30 seconds: for `hero`, `lift8` and `lift20` set the view again, wait for `MAPLOOK OK`, set
   `game:GetService("Lighting"):FindFirstChildOfClass("Atmosphere").Density` to 0.15, 1 second, picture `shots8/<map>-h15-<view>.jpg`, then to 0.19,
   1 second, picture `shots8/<map>-h19-<view>.jpg`. Each `view` puts the density back by itself.
   **And new pictures for the rock and the ground,** 2 minutes, on every map but `crevasse` and Slag Works: `MapLook_sheet.rbxmx` goes into the
   Plugins folder too (Output: `SHEET is there and waits`; if the window is already open and it doesn't load by itself, leave this out and say so).
   It lays thin sheets with the new pictures over what the camera sees at that moment, so the order counts: first `view lift8` as always, and when that
   is OK `workspace:SetAttribute("MapSheet", "all")` without moving the camera. Wait for `SHEET OK` (5 to 30 seconds), 3 seconds more, then the picture as
   `shots8/<map>-new-lift8.jpg`, and `workspace:SetAttribute("MapSheet", "off")`. The same with `lift20` and `lift28`. If it says `SHEET WRONG`, note the line and go on
   without it on all maps. `MapLook_cliff.rbxmx` isn't used any more: Roblox shows pictures from memory only on meshes, not on ground materials.
6. The order: `slag_works`, **then the trial of step 7**, `dry_dock`, `watch_hill`, `caldera`, `glacier`, `crevasse`, `fairground`. Push the pictures and the lines
   (`shots8/<map>-log.txt`) to the branch you may push to after each map, while the next one builds. Before each map: at least 4 GB of memory
   free, or stop there and report.
7. The trial, 2 minutes, after the pictures of `slag_works`: `workspace:SetAttribute("TrialRun", true)`, wait for `TRIAL done`. Then
   `workspace:SetAttribute("Trial8View", "<name>")` for `water`, `waterhigh`, `gems`, `gemsback`, `low`, `high`, `near`, `nearlava`, `offsets`, 1 second, a picture each,
   `shots8/trial-<name>.jpg`. **Push these at once.** Then delete the parts it made in the workspace (names that start with `Water` or `Gem`, and the tiles of the trial).
8. The answer to the trial comes as the file `tmp-map-look/CHOICE9.md` on `tmp/map-look` while the next maps build. Fetch it after the build of `glacier`, `crevasse` and
   `fairground`, and run its lines for that map (they are values for the attribute `MapLook`) before the pictures. If the file isn't there, take the pictures without it.
9. After the last map's pictures **close the window at once** without saving, take the plugins out of the Plugins folder, put "Show Hover Over" and the edit quality back as they were, and push the
   file `tmp-map-look/CLOSED9` (one line: the time, and how many Studio windows are open on the PC). Other threads wait for it.
10. Clean up: once everything is pushed, delete what this job made on the PC itself: `map-look-9.rbxl`, the plugins and the unpacked branch.
    Leave every file from earlier jobs and of other threads alone. Report how much space is free on C and D.

## Added at 3:50 PM Pacific: the sheet works now

`MapLook_sheet.rbxmx` failed on Watch Hill because one sheet was longer than 2,048 studs. It is fixed (each block of 1,000 studs gets sheets of its own).
After the pictures of `caldera`: close your own window without saving, put the new `MapLook_sheet.rbxmx` in the place of the old one in the Plugins folder, open the window
again as you did after `dry_dock`, and go on with `glacier`. Then take the `new-lift8`, `new-lift20` and `new-lift28` pictures of step 5 on `glacier`, `crevasse` and `fairground`.
They decide whether all seven maps get these pictures, so push the ones of `glacier` at once. If it says `SHEET WRONG` again, note the line and go on without it.

## Added at 4:05 PM Pacific: the second limit

Your guess was right: each square had four normals of its own. Now they share their corners, 9,241 normals in a sheet instead of 36,000. After the pictures of `crevasse`:
close your own window without saving, put the new `MapLook_sheet.rbxmx` in the place of the old one, open the window again and go on with `fairground`. Take the `new-` pictures
there for `lift8`, `lift20`, `lift28` and `hero`, and push them at once, before anything else. If it says `SHEET WRONG` again, go on without it.
