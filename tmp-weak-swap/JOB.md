# Test the first 100 rebuilt guns and legs in a local copy (about 45 minutes)

Everything here happens in ONE local copy of the game, in your own Studio window. Never open, save or publish the shared place (125952188173765), never publish the copy, never touch windows of others. Drive C needs at least 20 GB free. Report at once, with the exact words, when something is refused or a step fails twice.

Files: `WeakSwap.rbxmx`, `swap.luau`, `grid.luau`, `undo.luau`, `done.luau`, `parts.txt`, `old-models.luau`, folder `play/`, `check-models.luau`.

## A. The copy (no Studio yet)

1. Find a saved place file that holds the models of today: first in `D:\projects\mp-alpha-copies-20261224`, then in the newest local test copies of the other sessions. `lune run old-models.luau <file>` prints what is in it (it only reads). Take one with **815 models** in PartModels, the newest if there are several. If none has 815, stop and report what you found.
2. Copy that file into a new folder of yours, `D:\projects\mp-weak-swap-1\` (keep the original as it is), and work only on the copy.
3. `lune run old-models.luau <copy> parts.txt old-models-1.rbxm` saves today's models of the 100 parts to a file. That is the way back, keep it. Write down the counts and how many were saved. "without a model" must say none.
4. Put `WeakSwap.rbxmx` into Studio's local plugin folder. It holds asset IDs only, uploads nothing, and does nothing in a place without the attribute that `swap.luau` sets.

## B. The swap, in Edit

5. Open the copy in a new Studio window (`open_place` with `file_path`). Check that it is the local file.
6. Run all of `swap.luau` with `execute_luau` (Edit). It returns at once. Read the console until `WEAK ok: 104 of 104 models` or `WEAK WRONG` (up to 15 minutes). Write down the lines `WEAK before`, `WEAK moved`, `WEAK after`. On WRONG: report the line and wait.
7. Run `done.luau` (it deletes the old models from this copy, the file from step 3 keeps them). Write down `WEAK done`: these are the counts for the real swap.
8. Run all of `grid.luau`. It builds every part on a grey cube on each side and prints a line for each. `_G.WeakView(page, "front")` and `(page, "back")` move the camera: pages 1 to 9, 12 parts each. Take both pictures of each page. If `_G.WeakView` is gone in the next call, set the camera yourself: `local m = Vector3.new((page - 1) * 1500 + 225, 750, 0)`, Scriptable, field of view 50, `CFrame.lookAt(m + Vector3.new(-90, 70, -520), m)` for the front and `+520` for the back. Then delete `workspace.WeakGrid`.

Look at the pictures: a part without paint, pieces missing or loose, a white or black mesh, dark or see-through faces, two colors that flicker in one spot, a part that floats beside the cube or sits deep inside it.

9. Save the copy (`save_place`).

## C. Play

10. Follow `play/JOB.md` (all 8 pages). This is the important part: every gun left, right and on top while firing, every leg walking, standing and turning on a slope, one of each type in a dock.
11. While Play runs, on page 7 before the docks: run `check-models.luau` once in the Server and once in the Client datamodel, and copy all its lines. Known from before and fine: ForbiddenRailgun and ForbiddenMachineGun sizes.

## D. Clean up

12. Stop Play, run `play/clean.luau`, `save_place`, `close_place`, close only your window. Take `WeakSwap.rbxmx` out of the plugin folder. Keep the folder `D:\projects\mp-weak-swap-1\`.

## E. Report

Push to a new branch `tmp/weak-swap-1-result` (orphan or on top of this one, only these files): all pictures as .jpg (long side at most 1,600), `lines.txt` with every `WEAK` and `PLAY` line and the output of `check-models.luau`, and `report.md`. Never push the place file or `old-models-1.rbxm`. Then send me, at most 20 lines:
- the counts before and after (models, meshes, descendants)
- every part that looked wrong, with page and what you saw
- every LOOK line, and what the close-up showed
- red errors that name our scripts
- what you could not test
