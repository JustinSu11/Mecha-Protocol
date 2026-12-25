# See the reworked first arena in Roblox before anything is uploaded

About 45 minutes, in a window of your own, with a local file. Never the shared place (125952188173765), never publish, no uploads, no
screen recording, no question to Justin and nothing that needs a click from Justin. Never touch a window of another thread or of Justin
(RoomNoita is another game of theirs). Before you open the window: mouse and keys quiet for 3 minutes, at least 20 GB free on C, at least
17 GB of memory free, at most one other Studio window. If a script fails, fix that line in your copy, say what you changed and go on.

What is new: 475 changed or new meshes that have no ID yet. The plugin builds them in Studio's memory (EditableMesh), only in Edit. They are
**not** saved with the file and don't show in Play, so all pictures come from Edit in one session. Everything else is already uploaded.

1. `git fetch origin tmp/arena-look`, `git archive` it into a fresh folder. Copy `new-arena-test-12.rbxl` (your file of the last look, where the
   arena stands) to `new-arena-look-3.rbxl` in a folder of your scratchpad, and work only on this copy. Its Workspace needs the attribute
   `ArenaTrial`, which it has from last time.
2. Put `tmp-arena-look3/ArenaLook.rbxmx` (about 70 MB) into the Plugins folder and open the copy, at the highest graphics
   (`settings().Rendering.EditQualityLevel = Enum.QualityLevel.Level21`). Output shows `ALOOK is there and waits`.
3. `workspace:SetAttribute("ArenaLook", "build")`. About 18 minutes, an estimate: the meshes first, then the ground. Wait for
   `ALOOK OK build`. On `ALOOK WRONG` report all of its lines at once. Note the memory of Studio.
4. **The light first.** `workspace:SetAttribute("ArenaLook", "view near")`, wait for its `ALOOK OK`, then `"sky 1"`, `"sky 2"`, `"sky 3"`, `"sky 4"`,
   each with a picture, 1600 x 900, `shots3/sky<n>-near.jpg`. The same for the views `container_yard_in` and `pad7`. Push these twelve and report
   that they are there. Go on with `sky 2` without waiting, unless another number was named meanwhile.
5. **All views,** one after the other: `"view <name>"`, wait for `ALOOK OK view <name>`, 3 more seconds, a picture 1600 x 900,
   `shots3/<name>.jpg`: hero, edge, heap, pad7, pad20, antennas_up, robot_wreck, pad3, pad27, near, pad12, back, air, air2, refinery_in, tank_farm,
   harbor_in, building_site_up, crushed_cars_in, container_yard_in, town_in, quarry_in, train_wreck_in, power_plant_in. No panels, no selection boxes and no
   grid in the pictures. Don't move a camera to make a picture prettier. Only if the camera, the mech or the pilot is inside of something, move that
   one in `critic` in your copy, and say so with the numbers.
   Look at each one yourself: anything white, black, floating, a checkerboard, a missing mesh or a mech in the ground gets reported.
6. `"level 1"`, then pictures of `near`, `pad20`, `edge` and `back` as `shots3/level1-<name>.jpg`, then `"level 21"`. The far backdrop isn't in this
   build, so holes far away are fine. The question is whether the rocks and walls nearby keep their shape and the lifts are closed.
7. **Keep the window open** and push `shots3` with `shots3/log.txt` (every line that starts with `ALOOK`, and red errors) to the branch you may
   push to, without the .rbxl. Report: what looks wrong in plain words, the seconds of the build, the memory. Then wait up to 20 minutes for small
   trials of colors. After that, or when told, close the window without saving and take the plugin out of the Plugins folder.
