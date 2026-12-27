# Upload Dry Dock: 326 models and 69 pictures, in two parts

Justin approved it on 2026-12-27 at 18:59 UTC: they tapped "Upload all of it" on the card that names 326 models, 69 pictures and 1 loading picture (card
`cmsg_013YcjdT15FMYMxk1Hmrfr8tAu2MLAxAzHeR2LfitVwdt7`). The loading picture comes later and isn't part of this job.

- **Part 1**, now: `MechaDryDock.rbxmx` (310 models, `names.txt`) and `pictures/` (67).
- **Part 2**, the far view: `MechaDryDockFar.rbxmx` (16 models, `names-far.txt`) and `pictures-far/` (2). It gets pushed to this branch while part 1 runs. When
  part 1 is done, `git fetch` and look for it. If it isn't there yet, push the IDs of part 1, report, and end: part 2 then gets its own turn.

**Only with Justin's own typed or tapped yes for these uploads. Without it, upload nothing and say so.** It changes nothing in any place: no edit, no save, no
publish. This branch is never merged.

1. `git fetch origin tmp/dry-dock-upload`, then unpack only that branch's `tmp-dry-dock-upload` into a fresh folder with `git archive`.
2. At least 20 GB free on C, 10 GB of memory, and at most one other Studio window. If the shared place (125952188173765) is open in any window,
   Justin's included, stop and report: a second window would close the first.
3. Make sure that no other plugin of ours is in `%LOCALAPPDATA%\Roblox\Plugins`, then copy `MechaDryDock.rbxmx` into it. No recording. It only works in the shared place, and
   only uploads.
4. Open the shared place in a window of your own and write down its version number. The plugin starts by itself, prints `MESH <name> <asset ID>` for each model
   and `MECHA WRECKS DONE, 0 failed` at the end. If some fail, close without saving and open again: it goes on with the missing ones.
5. Meanwhile the pictures: a small web server on 127.0.0.1 that serves only `pictures`, then the Studio connector's `upload_image` for each file, exactly
   once. Say so if the tool shrinks one: the largest are 2048 x 2048.
   For part 2, take the first plugin out of the folder, copy the second one in, and open the shared place again.
6. Close your window **without saving**, compare the version number, and take the plugin out of the folder.
7. Write `ids.txt` with one line for each, `MESH <name> <id>` and `PICTURE <file name without .png> <id>`. Check the counts and that no ID is there twice.
   Commit it alone to `tmp/dry-dock-ids` and push it.
