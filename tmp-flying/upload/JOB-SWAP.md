# Flying parts: put the 54 uploaded models into the shared place

54 new models (12 rotors, 12 wings, 12 `Full`, 12 `Left` wings, 6 `LeftFull`), 304 meshes, all with new names. Nothing gets replaced. The game on `dev` doesn't know these parts yet, so players see no change. **Never publish, never restore a version, never "Download a Copy".**

All files are in `tmp-flying/upload/` of the branch `tmp/flying-playtest`.

1. **Wait for the coordinator's word.** Only then open the shared place, in one Studio window of your own. If somebody else has it open, wait and say so. Don't touch other windows or plugins.
2. **Backup:** note the current version number (save to Roblox once first and take that number). Note the counts of `ReplicatedStorage.PartModels`: children, and MeshParts below it. None of the 54 names (the file names in `models/parts/`) may be there yet. If one is, stop and say which. Close the window.
3. The upload is done (`JOB.md`), its IDs are in `flyingswap.rbxmx`. That file uploads nothing.
4. **Put the models in:** look into the Plugins folder first. If another job's loader is in there, stop and say which: one of those reacted to our signal before and built its own models. Then put `flyingswap.rbxmx` into Plugins, open the shared place and set `workspace:SetAttribute("BuildFlyingModels", true)`. Wait for the end. Expect 54 models, no `KEPT` and no `FAILED`.
5. **Check before saving:** all 54 names are in PartModels, every mesh in them has a size above 0, PartModels has 54 more children and 304 more MeshParts than in step 2. If anything is off, delete the new models, don't save, and report.
6. Take the plugin out and check that the attribute `BuildFlyingModels` is gone. Save once, note the version number, **don't publish**, close the window. Check that no `flying` plugin is left in the Plugins folder.
7. **Check the saved state:** open the shared place again and start a private Play test (never the public game). Run `show.luau` on the server. It builds three groups high above the map: Riot, Warlord and Forbidden, each a cube with a rotor on top, a wing on its right and the `Left` model on its left, with the `Full` models in a row behind. No `FLYSHOW missing` and no red line may show. Highest graphics quality, daylight. On the client, set `workspace.CurrentCamera.CameraType = Enum.CameraType.Scriptable`, then take a picture for each of these, with `workspace.CurrentCamera.CFrame = CFrame.lookAt(from, Vector3.new(0, 3000, 60))`:
   - front: `from = Vector3.new(0, 3060, -420)`
   - side: `from = Vector3.new(470, 3060, 60)`
   - above and behind: `from = Vector3.new(0, 3330, 360)`

   Look at: each left wing is the mirror image of the right one, upright, its front edge toward the front; "POLICE" on both Riot wings reads the right way; nothing is gray, missing or far from its model; the fan blades turn about their own middle without wobbling (compare two pictures). Take a close picture of anything that looks wrong. The other moving pieces don't move here: that needs the game's code.
8. Stop Play, close the window without saving. Report: backup version, saved version, the counts before and after, the pictures, every red line.
