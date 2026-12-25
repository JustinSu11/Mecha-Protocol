# Test the other 183 rebuilt guns and legs, 26 repaired parts and 8 bot pilots in a local copy (about 75 minutes)

Everything here happens in ONE local copy of the game, in your own Studio window. Never open, save or publish the shared place (125952188173765), never publish the copy, never touch windows of others. Drive C needs at least 20 GB free, and 17 GB of memory before you open the window. Report at once, with the exact words, when something is refused or a step fails twice.

Files: `WeakSwap_1.rbxmx` to `WeakSwap_4.rbxmx`, `swap.luau`, `grid.luau`, `undo.luau`, `done.luau`, `parts.txt`, `old-models.luau`, `pilots.luau`, `pilots-view.luau`, `save-pilots.luau`, `PilotLooks-old.rbxm`, folder `play/`, `check-models.luau`.

## A. The copy (no Studio yet)

1. The base is `D:\projects\mp-weak-swap-2\base.rbxl`, a copy of the shared place that the alpha session writes there: about **891 models** in PartModels, with the first 100 parts already in. `lune run old-models.luau <file>` prints what is in it (it only reads). `RiotEmp` and `StreetEmp` must be in it. Otherwise stop and report.
2. Copy that file to `weak-swap-test-4.rbxl` in the same folder and work only on the copy.
3. `lune run old-models.luau <copy> parts.txt old-models-2.rbxm` saves today's models of the 209 parts to a file. That is the way back, keep it. Write down the counts and how many were saved. "without a model" must say none.
4. Right before you open your window, put the four `WeakSwap_*.rbxmx` into Studio's local plugin folder. They hold asset IDs only, upload nothing, and only answer their own signals `BuildWeakParts2_1` to `_4`.

## B. The swap, in Edit

5. Open the copy in a new Studio window (`open_place` with `file_path`). Check that it is the local file.
6. Run all of `swap.luau` with `execute_luau` (Edit). It returns at once. After 10 seconds it must print `WEAK all plugins are building`; if it names plugins that are not loaded, close without saving and start again. Then read the console until `WEAK ok: 369 of 369 models` or `WEAK WRONG` (up to 40 minutes). Write down the lines `WEAK before`, `WEAK moved`, `WEAK after`, and how long it took. On WRONG: report the line and wait.
7. Run `done.luau` (it deletes the old models from this copy, the file from step 3 keeps them). Write down `WEAK done`: these are the counts for the real swap. Take the plugins you put in out of the folder now.
8. Run all of `grid.luau`. It builds every part on a grey cube on each side and prints a line for each. `_G.WeakView(page, "front")` and `(page, "back")` move the camera: pages 1 to 18, 12 parts each. Take both pictures of each page. If `_G.WeakView` is gone in the next call, set the camera yourself: `local m = Vector3.new((page - 1) * 1500 + 225, 12750, 0)`, Scriptable, field of view 50, `CFrame.lookAt(m + Vector3.new(-90, 70, -520), m)` for the front and `+520` for the back. Then delete `workspace.WeakGrid`.

Look at the pictures: a part without paint, pieces missing or loose, a white or black mesh, dark or see-through faces, two colors that flicker in one spot, a part that floats beside the cube or sits deep inside it.

## C. The pilots, in Edit

9. If `ServerStorage.PilotLooks` is missing, this copy is older than version 434: insert `PilotLooks-old.rbxm` under ServerStorage first.
10. Run `pilots-view.luau` and take the pictures of step 12 once **before** the change. Then run all of `pilots.luau`. It must print `PILOT done: 8 of 8 looks`, and no line `PILOT WRONG`.
11. Run `pilots-view.luau` again. Each pilot must have 14 worn pieces.
12. The pilots stand in three rows of eight, 7 studs apart: straight, head down, head up. Camera: Scriptable, field of view 40, `local m = Vector3.new(-4000 + (n - 1) * 7, 12890.5, 0)`, `CFrame.lookAt(m + Vector3.new(2.5, 1, -8), m)`. Take one picture of each pilot from the front (`n` = 1 to 8) and from behind (`+8` for the last number), and one of the heads of each row for two pilots with a hat or helmet.
    Look for: hair or skull through the hat, eyes or face covered, worn pieces that float or sink deep, a collar that cuts into the head when it nods. Then delete `workspace.PilotView`.
13. Save the copy (`save_place`).

## D. Play

14. Follow `play/JOB.md` (all 15 pages). This is the important part.
15. While Play runs, before the docks page: run `check-models.luau` once in the Server and once in the Client datamodel, and copy all its lines. Known from before and fine: ForbiddenRailgun and ForbiddenMachineGun sizes.
16. After `play/clean.luau`: press Play as usual, with `workspace:SetAttribute("Bracket", "Rookie")` set in Edit before (this copy only, take it out afterwards). Go to the yard or the docks, find two bot pilots in their rigs, and take two pictures from about 15 studs. They must move their arms and heads with their new outfits on.

## E. Clean up

17. Stop Play, `save_place`, `close_place`, close only your window. Check that none of your plugins is left in the plugin folder. Keep the folder `D:\projects\mp-weak-swap-2\`.
18. `lune run save-pilots.luau <copy> PilotLooks.rbxm`. It must say 14 worn meshes for each of the eight.

## F. Report

Push to a new branch `tmp/weak-swap-2-result` (orphan or on top of this one, only these files): all pictures as .jpg (long side at most 1,600), `lines.txt` with every `WEAK`, `PILOT` and `PLAY` line and the output of `check-models.luau`, `PilotLooks.rbxm` from step 18, and `report.md`. Never push the place file or `old-models-2.rbxm`. Then send me, at most 20 lines:
- the counts before and after (models, meshes, descendants), and how long the swap took
- every part or pilot that looked wrong, with page and what you saw
- every LOOK line, and what the close-up showed
- red errors that name our scripts
- what you could not test
