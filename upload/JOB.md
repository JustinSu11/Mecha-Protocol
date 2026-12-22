# Moving tracks and spinning fans: Studio job

Never merge this branch. Justin approved the look and asked that the tracks move (request D94). The clip of the belts: `part-remakes/tracks-and-fans/moving-belts.mp4` in the project files.

Files here: `MechaTrackBelts.rbxmx` (plugin, uploads 26 meshes: 15 rows of belt links and the 11 of ColossusTrack without its still belt), `spinners.luau` (makes marked copies), `spinners-check.luau` (compares them), `spinners-install.luau` (swaps them), `place.luau` (builds a local test place). The three spinners files each return one function.

**Never publish. Never restore a version. If a prompt or refusal blocks a step, stop there, say which one, and leave the place as it was.**

## A. Upload the meshes

1. Take older `Mecha*.rbxmx` plugins out of Studio's Plugins folder: they start on the same signal. Put `MechaTrackBelts.rbxmx` there.
2. Open the shared place. The plugin uploads the 26 meshes and adds nothing to the place. Wait for "every mesh is uploaded". Save the `MESH ...` lines as `mesh-ids.txt` and push it to your branch.

## B. Local copy

3. Build a local test place from branch `measure/belts` (its code is the game's plus a speed test): `git archive origin/measure/belts src default.project.json rokit.toml` into a new folder, `rojo build`, then `lune run place.luau <a local map> code.rbxl belts-test.rbxl`. Open it in a second Studio window. It must have the 24 track and hover pad models in `ReplicatedStorage.PartModels`.
4. In Edit: `oldColossus = PartModels.ColossusTrack:Clone()`. Set Workspace attribute `BuildKitModels` = true and wait until the plugin is done. Now `PartModels.ColossusTrack` has no belt, and `ReplicatedStorage.LookModels.TrackBelts` has 15 meshes.
5. `copies = build(PartModels, LookModels.TrackBelts)`, then `ok, report = check(PartModels, copies)`. It must return true with 24 lines. Then `install(PartModels, copies, ServerStorage, oldColossus, LookModels.TrackBelts)` returns 24. Variables do not carry over between calls: park `oldColossus` in ServerStorage under the name `OldColossusTrack` until the install takes it.
6. Drive in Play. A tank with JunkTrack, one with MilitaryTrack and one with ColossusTrack: ahead, back, turning on the spot. The belts run with the ground, the lower run standing still against it, without gaps or jumps where a straight piece meets a bend. A mech on RiotHoverPad: the fan spins, faster when it moves. Put a block beside the pad and look whether the fan's hub touches it. One screenshot of each.
7. Speed: set Workspace attributes `MechTest` = 0 and `CrowdBench` = true, then Play with the window at its normal size. It runs about 5 minutes with 32 tanks. Copy the lines that start with `CROWD`. If "tanks with belts" is more than 3 FPS below "tanks without belts", stop and report. Don't go on to C.
8. Close the local place as before (`save_place`, then `close_place`).

## C. Shared place

9. Save a backup version to Roblox and note its number. Count the models in PartModels.
10. Do steps 4 and 5 there. If check returns false or anything errors, put `oldColossus` back, delete `LookModels.TrackBelts`, and stop.
11. The count of models is the same as before. The old 24 and TrackBelts are in `ServerStorage.OldPartModels.BeforeSpinners`. No other model changed.
12. Save to Roblox and note the number. Take the plugin out of the Plugins folder.

## Report

Backup and saved version, the check's report, the counts, the `CROWD` lines, what the drive looked like, the hub's clearance, and the pushed `mesh-ids.txt`. Push the screenshots with it.
