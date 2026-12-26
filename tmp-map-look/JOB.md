# See the seven new maps in Studio before anything gets uploaded

About 90 minutes, in one window of your own, with a local file. **Never the shared place (125952188173765), never publish, no upload, no
screen recording, nothing that needs a click from Justin.** Don't save the file. Before you open the window: mouse and keys quiet for 3
minutes, at least 20 GB free on C, at least 17 GB of memory free, at most one other Studio window, and nobody measures a frame rate right
now. If one of them isn't so, open nothing and report the numbers. Never touch another window. If a script fails, fix that line in your
copy, say what you changed and go on.

**What it does.** The plugin `shared` builds the 475 new pieces that all maps have in common in Studio's memory
(`AssetService:CreateEditableMesh`), once. After that each map has a plugin of its own that puts it into a copy of the first arena's test
file, one after the other. Nothing is uploaded, so everything happens in Edit and in one session. Closing the window throws it away.

1. A fresh folder. `git fetch origin tmp/map-look` and `git archive` its folder `tmp-map-look`. Copy the first arena's test file to
   `map-look-2.rbxl` in your folder and never change the original:
   `C:\Users\justi\AppData\Local\Temp\claude\s\958771062813\scratchpad\arena12\new-arena-test-12.rbxl` (47.6 MB). Never press Play in it:
   the first arena's drives would start.
2. Put all eight `MapLook_*.rbxmx` into the Plugins folder (105 MB together) and open `map-look-2.rbxl`, highest graphics quality
   (`settings().Rendering.EditQualityLevel = Enum.QualityLevel.Level21`). Output shows `MAPLOOK <name> is there and waits` eight times. If
   not, `workspace:GetAttribute("ArenaTrial")` has to be true.
3. `workspace:SetAttribute("MapLook", "shared build")`, once. About 5 minutes. Wait for `MAPLOOK OK shared build`.
4. For each map: `workspace:SetAttribute("MapLook", "<map> build")`. Wait for a line that starts with `MAPLOOK OK` or `MAPLOOK WRONG`, up
   to 15 minutes for the first map and less for the others. Keep every `MAPLOOK` line and the line `ground against the map`. **If it ends
   with `WRONG`, report its lines at once.** Note the memory of the Studio process.
5. The pictures: `workspace:SetAttribute("MapLook", "<map> view <name>")`, wait for `MAPLOOK OK`, then 2 more seconds, then a picture of
   the view, 1600 x 900, `shots/<map>-<name>.jpg`, without panels, selection boxes or grid. Names: `lift0`, `lift4`, `lift8`, `lift12`,
   `lift16`, `lift20`, `lift24`, `lift28`, `hero`, `place`, `air`. **Look at each one:** anything white, black, floating, a checkerboard, a
   missing mesh or a mech in the ground gets reported. Don't move a camera to make a picture prettier. Only if it is inside of something,
   move it and say by how much.
   Only for Dry Dock, after its eleven pictures: `dry_dock tint Concrete #a39f97`, then the views `lift8`, `place` and `air` once more as
   `shots/dry_dock-<name>-salt.jpg`. This tries a darker salt.
6. Push the pictures and the lines (`shots/<map>-log.txt`) to the branch you may push to, after each map, and report that they are there.
   Then the next map in the same window: step 4 again, step 3 never again. The order: `dry_dock`, `glacier`, `crevasse`, `caldera`,
   `slag_works`, `fairground`, `watch_hill`. Before each one: at least 4 GB of memory free, or stop there and report.
7. After the last map keep the window open for up to 20 minutes, I may send trials of colors (`tint`). After that, or when told: close the
   window without saving, take the plugins out of the Plugins folder, and say so.
8. Clean up: once the pictures and lines are pushed, delete what this job made on the PC itself: `map-look-2.rbxl`, the plugins and the
   unpacked branch. Leave every file from earlier jobs and of other threads alone. Say how much space is free on C and D.
