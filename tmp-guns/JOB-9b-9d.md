# Last two packages: 9b and 9d

Same rules as in `JOB.md`: only a LOCAL copy, one Studio window of yours, never the shared place, never publish, never restore a version, don't touch windows or programs that others opened. Pictures of the Studio window only.

**Time: the list of the swap closes at 10:25 PM San Diego time.** So push after each step. PR 1108 is merged: take the newest `origin/dev` into your local copy (it has `cutter` in `src/shared/RemakeForbiddenGuns.luau`).

**Start now, don't wait for the upload.** The two plugins in `tmp-guns/look-local/` (`.rbxmx.gz`, unpack them with Python's `gzip`) build the models from their points right in your local copy. They upload nothing, and they do nothing in the shared place. Install them like the other packages and set the Workspace attribute `BuildKitModels = true`. Two differences to the packages with IDs:
- The meshes stay only in this Studio window. Don't save the copy and open it again, or they are gone.
- In a playtest the plain meshes are invisible, because meshes without an ID don't come along. So judge the look in edit mode, and in the playtest only the shots, the hits and the errors. For ForbiddenBlade the plugin builds the models again on the player's side, so its full model should show there. If it doesn't, say so and go on.

If a mesh can't be built this way, push the error and wait for the packages with IDs (`tmp-guns/9b`, `tmp-guns/9d`).

## 9b: 24 parts (Junk, Salvage, Street, Riot, Military, Siege x Cannon, MachineGun, Flak, Blade)
They have no `Full` model and no effect: one model for close up and far away.
1. Install as before. Expect 24 names (list: `names-9b.txt` in `look-local`), no KEPT, no FAILED.
2. Pictures first, by day, all four parts of one tier in ONE picture, side by side and seen from the side, each put on a block by `PartBlock.create` so that a wrong facing shows: `studio/9b-<tier>.jpg`, six pictures. Push right away.
3. Play by day: shoot each gun once at a standing mech and hit it with each blade. Does the shot start at the tip of the barrel? Which way does the part face? Any red error?
4. `result-9b.md`: one line for each part. Push right away.

## 9d: 1 part (ForbiddenBlade, shown to players as Reality Cutter)
1. Install as before. Expect 1 name. Then restart the playtest, so the effect starts fresh.
2. `studio/ForbiddenBlade.jpg` (Full) and `studio/ForbiddenBlade-plain.jpg`, by day. Push right away.
3. Play by day with the blade on the right and on the left side: `play/ForbiddenBlade.jpg`, `play/ForbiddenBlade-left.jpg`. Look for: two thin rings that stand still around the bright break, light that flares up once a second, a lamp that throws a hard spot, splinters that hang in the wrong place, a hit on a standing mech from both sides, red errors.
4. `result-9d.md`. Push right away.
