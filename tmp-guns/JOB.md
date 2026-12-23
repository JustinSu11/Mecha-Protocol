# Local test: 20 remade cannons, machine guns, flak guns and blades of tier 7 and up

Only in a LOCAL copy of the place, in a Studio window and worktree of its own, next to the other jobs. Don't open, change or save the shared place. Never publish, never restore a version, never use "Download a Copy". Don't touch or close windows that other jobs opened. Don't measure FPS.

The looks passed the review that Justin asked for on 2026-12-22, 23:30 UTC. This only checks them in Roblox. The meshes are uploaded already: each plugin holds asset IDs and uploads nothing.

**Now, before any package is there:** make a worktree from `origin/dev` (it needs `src/shared/RemakeHeavyBlades.luau`). Build a local place with its `src`, the same way as the earlier local tests (the specials test used a copy of `MechaProtocol-playtest\d74\full5.rbxl` with Shared, Server and Client swapped in).

**Then for each package** `tmp-guns/<number>/` on the branch `tmp/guns-test`, as they arrive. Fetch the branch every 3 minutes until packages 7a, 7b, 7c (five flak guns) and `arms` are there, and stop at 10:15 PM San Diego time:
1. In ReplicatedStorage.PartModels, move the models that have a name from `names.txt` to ServerStorage.OldPartModels.BeforeGuns. Note which parts had no model.
2. Install the package's plugin, set the Workspace attribute `BuildKitModels = true`. Expect every name, no KEPT, no FAILED. Take the plugin out after it.
3. One daylight picture (ClockTime 14) of EACH part's `Full` model, seen like the middle picture in `look/<ID>.jpg`, filling most of the picture: `studio/<ID>.jpg`. The plain model from the same camera: `studio/<ID>-plain.jpg`.
4. Push these pictures right away, before you go on.
5. Play by day, and put the package's parts on test mechs. Take one picture of each part from about 40 studs with its effect running: `play/<ID>.jpg`. Shoot each gun once and hit something with each blade.
6. Look for: a shot that starts beside the barrel or behind its tip, a part facing the wrong way, an effect in the wrong place, light that hides the shape, a lamp that throws a hard colored spot on the block or the ground (name the part and how strong), pieces that stay behind when the mech drives or turns, a jump in shape when the plain model takes over far away, dark slivers, red errors in the output.
7. Write one line for each part into `result-<number>.md`: ok, or what is wrong and where. Say which checks you did not do. Push, then take the next package.

Push only to your own branch `claude/project-thread-nw4n1l` (folder `tmp-guns-results/`). Look at every picture yourself before you call a part ok.
