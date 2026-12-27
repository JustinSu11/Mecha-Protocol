# Upload Dry Dock: COUNT_M models and COUNT_P pictures

**Only with Justin's own typed or tapped yes for these uploads. Without it, upload nothing and say so.** It changes nothing in any place: no edit, no save, no
publish. This branch is never merged.

1. Take `MechaDryDock.rbxmx` and `pictures/` of this folder. `names.txt` lists the models.
2. At least 20 GB free on C, 10 GB of memory, and at most one other Studio window. If the shared place (125952188173765) is open in any window,
   Justin's included, stop and report: a second window would close the first.
3. Make sure that no other plugin of ours is in `%LOCALAPPDATA%\Roblox\Plugins`, then copy `MechaDryDock.rbxmx` into it. It only works in the shared place, and
   only uploads.
4. Open the shared place in a window of your own and write down its version number. The plugin starts by itself, prints `MESH <name> <asset ID>` for each model
   and `MECHA WRECKS DONE, 0 failed` at the end. If some fail, close without saving and open again: it goes on with the missing ones.
5. Meanwhile the pictures: a small web server on 127.0.0.1 that serves only `pictures`, then the Studio connector's `upload_image` for each file, exactly
   once. Say so if the tool shrinks one: the largest are 2048 x 2048.
6. Close your window **without saving**, compare the version number, and take the plugin out of the folder.
7. Write `ids.txt` with one line for each, `MESH <name> <id>` and `PICTURE <file name without .png> <id>`. Check the counts and that no ID is there twice.
   Commit it alone to `tmp/dry-dock-ids` and push it.
