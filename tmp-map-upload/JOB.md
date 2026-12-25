# Upload the seven new maps: 343 models and 14 pictures

Uploads the 343 meshes in `names.txt` and the 14 pictures in `pictures/`, from the account that is signed in to Studio. They are the
landmarks, trees, small things and far backdrops of the maps Dry Dock, Glacier Steps, The Crevasse, Old Fairground, Watch Hill, The
Caldera and Slag Works. Justin approved their look on 2026-12-25 00:07 UTC ("Yeah that works for the maps"). Justin's own typed yes for these
uploads comes with the instructions of this job. **Without it, upload nothing and say so.** **It changes nothing in any place: no edit,
no save, no publish.** This branch is never merged.

Only go on when this session was told that it is its turn for the shared place, and only after the upload of the first arena
(`tmp-arena-upload`) is done. About 25 minutes. No screen recording, no question to Justin, and nothing that needs a click from Justin.

1. A fresh folder: `git fetch origin tmp/map-upload`, `git archive origin/tmp/map-upload tmp-map-upload | tar -x -C <folder>`.
2. Check that drive C has at least 20 GB free, that at least 10 GB of memory are free, and that at most one other Studio window is
   open. Otherwise stop and report. Look at all open Studio windows. If the shared place (125952188173765) is open in any of them,
   Justin's included, **stop and report**: a second window would close the first one. Never close a window you didn't open.
3. Make sure that `MechaWrecks.rbxmx` of the first arena isn't in `%LOCALAPPDATA%\Roblox\Plugins` anymore: both print the same words.
   Then copy `MechaMaps.rbxmx` into that folder. It only does something in the shared place, and only uploads.
4. Open the shared place in a window of your own. Write down its version number. The plugin starts by itself. In Output it prints
   `MESH <name> <asset ID>` for each mesh and `MECHA WRECKS DONE, 0 failed` at the end. It keeps the IDs, so if it stops or some fail,
   close your window without saving, open it again, and it goes on with the missing ones. If a prompt appears or Roblox refuses an
   upload, stop and report the exact words.
5. Meanwhile the pictures: a small web server on 127.0.0.1 that serves only `tmp-map-upload/pictures`, then the Studio connector's
   `upload_image` for each of the 14 files, one after the other, each exactly once. If one fails without an ID, say so before you try
   it again. Stop the server afterwards. All are 2048 x 2048. If the tool shrinks them, say so.
6. Close your window **without saving**. Write down the version number again. Take the plugin out of the folder.
7. Write `ids.txt`: one line for each, `MESH NeedlesEye_rock1 123...`, `MESH glacier.FarGround 123...` and
   `PICTURE glacier.FarWrecks 123...`, with the names of the files without `.png`. Check that it has the 343 names of `names.txt`,
   14 pictures and no ID twice. Commit it alone to a new branch `tmp/map-upload-ids` and push it. No pull request.
8. Report both version numbers, the counts, how long it took, and anything that went wrong.
