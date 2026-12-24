# Try the new arena's ground in a local test copy

About 30 to 45 minutes. Nothing here touches the shared place.

**Rules.** Never open, save or publish the shared place. Work in one Studio window that you open yourself, and leave every other Studio window alone: another job runs in one of them. Never record the screen. Take pictures only with the Studio connector's `screen_capture` of your own window. Upload nothing. If Studio or the PC gets so slow that it bothers the other window, stop and report. If something is refused, don't look for a way around it: report it.

1. Fetch the branch `tmp/new-arena` into your own worktree or a new temp folder, with `git fetch origin tmp/new-arena` and `git archive`. Don't touch the checked out branch. The files are in `tmp-arena/`.
2. Find the newest local copy of the Mecha Protocol map on this PC (`*.rbxl` in the temp folders of earlier jobs, for example those of `tmp/bright-sky` or the hangar). It needs `Workspace.SoloYard.Arena.ModuleSlots`. Copy it, never edit the original. Say which file you took and its date.
3. In `tmp-arena/`: `lune run bake.luau <copy.rbxl> <new-arena-test.rbxl>` (lune is in `~/.rokit/bin`). Keep its list of what stands in the arena.
4. Open a new Studio window and open `new-arena-test.rbxl` in it with the connector's `open_place`. Check with `list_roblox_studios` that you talk to that window before every step.
5. In Edit, with `execute_luau`:
   - `require(game.ServerStorage.NewArena.Ground).keep(workspace.SoloYard)`, which copies today's ground. Note the seconds. If it hits a limit or takes over 5 minutes, report that.
   - `require(game.ServerStorage.NewArena.Ground).write(workspace.SoloYard, 20)`, and note the seconds it prints. The whole ground has 2,040 squares. Squares on the edge take longest, and the first 20 are edge squares. If the whole would take over 20 minutes, report before going on.
   - `require(game.ServerStorage.NewArena.Ground).write(workspace.SoloYard)`. If `execute_luau` has a time limit, wrap it in `task.spawn` and watch the console for `2040 squares in ... seconds`.
   - `require(game.ServerStorage.NewArena.Ground).marks(workspace.SoloYard)`
   - `local look = require(game.ServerStorage.NewArena.Look) look.clear(workspace.SoloYard) look.light() look.measure(workspace.SoloYard) look.lifts(workspace.SoloYard)`. Keep everything it prints.
6. Set the highest graphics quality if a script can. For each of `air`, `over`, `low`, `road`, `flats`, `ring`, `pit`: run `require(game.ServerStorage.NewArena.Look).at("<name>")`, wait two seconds, take a `screen_capture`, and save it as `<name>.jpg`.
7. Look at the pictures yourself. Say plainly what is wrong with the ground: steps, holes, blocky or floating bits, seams between squares, washed out or dark colors, textures that repeat, parts of the hangar floor that show, and anything in the pit.
8. Save the local file with `save_place`, then `close_place`. Close only your own window. Keep the file and say where it is.
9. Push the pictures to `tmp/new-arena` in `tmp-arena/shots/`. If a picture can't be saved as a file, describe it.

Report: the file you started from, all printed lines, the seconds for `keep`, for 20 squares and for the whole ground, and what you saw.
