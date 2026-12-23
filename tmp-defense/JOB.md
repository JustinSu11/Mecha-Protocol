# Local test: remade ram plates, shields, EMP and blink parts

Only in a LOCAL copy of the place, in a Studio window and worktree of its own, next to the other jobs. Don't open, change or save the shared place. Never publish, never restore a version, never use "Download a Copy". Don't touch or close windows that other jobs opened. Don't measure FPS.

The looks passed the review that Justin asked for on 2026-12-22, 23:30 UTC. This only checks them in Roblox. The meshes are uploaded already: the plugin holds asset IDs and uploads nothing.

1. Make a worktree from `origin/dev` (it needs `src/shared/RemakeEmps.luau`; if that isn't there, take `origin/feat/scratch-defense`). Build a local place with its `src`, the same way as the earlier local tests.
2. In ReplicatedStorage.PartModels, MOVE the models that have a name from `names.txt` (plain and Full) to ServerStorage.OldPartModels.BeforeDefense, and note which ones.
3. Install the plugin of this folder, and set the Workspace attribute `BuildKitModels = true`. Expect every name with 6 meshes, no KEPT, no FAILED.
4. Before playing: one daylight screenshot of EACH new part alone (the Full one), from the front at an angle like in `look.jpg`, filling most of the picture, saved as `studio/<ID>.jpg`. A reviewer compares it with the approved look.
5. Play by day. Put the parts on test mechs: each once on the front or a side and once on top. Take pictures from about 40 studs and from the normal camera, two moments 3 seconds apart. Film 8 seconds of each group if that is quick.
6. Look for: light that hides the part's shape, an effect in the wrong place or facing the wrong way, pieces that float off when the mech drives or turns, a jump in shape when the plain model takes over far away, dark slivers on the plain model, red errors in the output.
7. Use one shield, one EMP and one blink in a fight: the ability has to work as before. Hit something with one ram plate.
8. Push pictures and a `result.md` (a line for each part: ok, or what is wrong) to your own branch right after each package, before you start the next one. Take the plugin out again at the end.

The packages arrive here on the branch `tmp/defense-test`, in `tmp-defense/1` and so on, each with its plugin and `names.txt`. Start with package 1, and report after it.
