# Second try of the new arena's ground in a local test copy

About 30 minutes. Nothing here touches the shared place. Justin approved building this arena in a test copy on 2026-12-24 at 07:20 UTC ("Build this arena").

**Rules.** Never open, save or publish the shared place. Work in one Studio window that you open yourself, and leave every other Studio window alone. Never record the screen. Take pictures only with the Studio connector's `screen_capture` of your own window. Upload nothing. Don't measure FPS. If Studio or the PC gets so slow that it bothers the other windows, stop and report. If something is refused, don't look for a way around it: report it.

1. Fetch the branch `tmp/new-arena` into your own worktree or a new temp folder. Don't touch the checked out branch. The files are in `tmp-arena/`.
2. Copy the same map as in the first try: `C:\Users\justi\AppData\Local\Temp\claude\s\290514678917\scratchpad\bay\map.rbxl` (23 December 2026). If it is gone, take the newest local copy that has `Workspace.SoloYard.Arena.ModuleSlots`. Never edit the original.
3. In `tmp-arena/`: `lune run bake.luau <copy.rbxl> <new-arena-test-2.rbxl>` (lune is in `~/.rokit/bin`).
4. Open a new Studio window and open that file in it with the connector's `open_place`. Check with `list_roblox_studios` that you talk to that window before every step.
5. In Edit, with `execute_luau`. Keep everything it prints:
   - `local ground = require(game.ServerStorage.NewArena.Ground) ground.keep(workspace.SoloYard)`
   - `ground.write(workspace.SoloYard)` (about 35 seconds last time; wrap it in `task.spawn` if the connector has a time limit). It first prints one line with 65 numbers, "height over the cell". Keep that line.
   - `ground.marks(workspace.SoloYard)`
   - `local look = require(game.ServerStorage.NewArena.Look) look.clear(workspace.SoloYard) look.light() look.measure(workspace.SoloYard) look.lifts(workspace.SoloYard)`
6. Set the highest graphics quality if a script can. For each of `air`, `over`, `low`, `road`, `flats`, `ring`, `pit`: run `require(game.ServerStorage.NewArena.Look).at("<name>")`, wait three seconds, take a `screen_capture`, and save it as `<name>.jpg`.
7. **Tune the colors, at most three rounds.** In `low.jpg` and `flats.jpg`, measure the average color of a sunlit patch of each kind of ground with a small script (Python or PowerShell, on the saved picture). Wanted, as red, green, blue:
   - sand (`Sand`): 190, 146, 108
   - dirt road (`Mud`): 140, 118, 102
   - wheel tracks in the road (`Salt`): 112, 94, 82
   - bare patches (`Ground`): 166, 126, 94
   - rock in the sun (`Rock`): 152, 128, 108, with darker layers (`Slate`) and lighter ones (`Basalt`) about 20 below and above it
   Change a color with `workspace.Terrain:SetMaterialColor(Enum.Material.<name>, Color3.fromRGB(r, g, b))`. The picture doesn't follow the number in a straight line, so go halfway each time. Within 12 of each number is good. If a texture is so pale or blue that its color can't be reached, say so. Then take all seven pictures again.
8. Look at the pictures yourself. Say plainly what is wrong: steps, ripples, holes, blocky or floating bits, seams between squares, washed out or dark colors, textures that repeat, rock layers that look like stripes painted on, parts of the hangar floor that show, and anything in the pit.
9. Try the way back: `ground.restore(workspace.SoloYard)`, take one picture with `at("over")` as `restored.jpg`, and say if today's ground, lifts and colors are back. Then run `ground.write` and `ground.marks` again.
10. Save the local file with `save_place`, then `close_place`. Close only your own window. Keep the file and say where it is.
11. Push the pictures in `tmp-arena/shots-2/` to a branch your git rules allow.

Report: all printed lines, the seconds, the final numbers of the seven colors, the measured picture colors, and what you saw.
