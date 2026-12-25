# See the new maps in Studio before anything gets uploaded

About 25 minutes for the first map and 20 for each other one, in one window of your own, with a local file. **Never the shared place
(125952188173765), never publish, no upload, no screen recording, nothing that needs a click from Justin.** Don't save the file. Before you
open the window: at least 20 GB free on C, at least 17 GB of memory free, at most one other Studio window, and nobody measures a frame
rate right now. If one of them isn't so, open nothing and report the numbers. Never touch another window. If a script fails, fix that
line in your copy, say what you changed and go on.

**What it does.** One plugin for each map builds it into a copy of the first arena's test file. The new meshes are not uploaded: Studio
builds them in its memory (`AssetService:CreateEditableMesh`), so everything happens in Edit and in one session. Closing the window
throws it away.

1. A fresh folder. `git fetch origin tmp/map-look` and `git archive` its folder `tmp-map-look`. Copy the first arena's test file, which
   was saved after its step `done`, to `map-look-1.rbxl` in your folder, and never change the original:
   `C:\Users\justi\AppData\Local\Temp\claude\s\958771062813\scratchpad\arena12\new-arena-test-12.rbxl` (47.6 MB). Never press Play in
   it: the first arena's drives would start.
2. Put `MapLook_<map>.rbxmx` for the maps of this job into the Plugins folder and open `map-look-1.rbxl`, highest graphics quality.
   Output shows `MAPLOOK <map> is there and waits` for each. If not, `workspace:GetAttribute("ArenaTrial")` has to be true.
3. In Edit: `workspace:SetAttribute("MapLook", "<map> build")`. Wait for a line that starts with `MAPLOOK OK` or `MAPLOOK WRONG`, up to 20
   minutes. Keep every `MAPLOOK` line and the line `ground against the map`. **If it ends with `WRONG`, report its lines at once.** Note the
   memory of the Studio process.
4. The pictures: `workspace:SetAttribute("MapLook", "<map> view <name>")`, wait for `MAPLOOK OK`, then 4 seconds, then a picture of the
   view, 1600 wide, `shots/<map>-<name>.jpg`. Names: `lift0`, `lift4`, `lift8`, `lift12`, `lift16`, `lift20`, `lift24`, `lift28`, `hero`,
   `place`, `air`. **After the first one, look at it and report right then:** are the landmark, trees and corals there, or a pink and
   black or cyan checkerboard, or nothing?
   Only for Dry Dock, after its eleven pictures: `dry_dock tint Concrete #a09b90`, `dry_dock tint NeedlesEye #c9a68c`, then the views
   `lift8`, `place` and `air` once more as `shots/dry_dock-<name>-pale.jpg`. This tries a pale arch and a darker salt.
5. Push the pictures and the lines (`shots/<map>-log.txt`) to the branch you may push to, after each map, and report that they are there.
   Then the next map in the same window: step 3 again. The order: `dry_dock`, `glacier`, `crevasse`, `caldera`, `slag_works`,
   `fairground`, `watch_hill`. Before each one: at least 5 GB of memory free, or stop there and report.
6. At the end: close the window without saving, take the plugins out of the Plugins folder, and say so.
