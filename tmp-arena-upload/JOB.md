# Upload the first arena's new and changed models: 941 meshes and 16 pictures

Uploads the 941 meshes in `names.txt` and the 16 pictures in `pictures/`, from the account that is signed in to Studio. They are the arena after
round 19 of the critics (2026-12-26) with the shared fixes of all maps. Justin's own typed yes for these uploads comes with the instructions of this job.
**Without it, upload nothing and say so.**
**It changes nothing in any place: no edit, no save, no publish.** This branch is never merged.

Only go on when this session was told that it is its turn for the shared place. About 80 minutes (an estimate: the first 295 took about 25). No screen recording, no question to
Justin, and nothing that needs a click from Justin.

1. A fresh folder: `git fetch origin tmp/arena-upload`, `git archive origin/tmp/arena-upload tmp-arena-upload | tar -x -C <folder>`.
2. Check that drive C has at least 20 GB free, that at least 10 GB of memory are free, and that at most one other Studio window is
   open. Justin may be at the PC: start when mouse and keys were quiet for 3 minutes, and wait up to 60 minutes for that and for the windows. Look at all open Studio windows. If the shared place (125952188173765) is open in any of them,
   Justin's included, **stop and report**: a second window would close the first one. Never close a window you didn't open.
3. If an older `MechaWrecks.rbxmx` lies there, replace it. Copy `MechaWrecks.rbxmx` into `%LOCALAPPDATA%\Roblox\Plugins`. It only does something in the shared place, and only uploads.
4. Open the shared place in a window of your own. Write down its version number. The plugin starts by itself. In Output it prints
   `MESH <name> <asset ID>` for each mesh and `MECHA WRECKS DONE, 0 failed` at the end. It keeps the IDs, so if it stops or some fail,
   close your window without saving, open it again, and it goes on with the missing ones. If a prompt appears or Roblox refuses an
   upload, stop and report the exact words.
5. Meanwhile the pictures: a small web server on 127.0.0.1 that serves only `tmp-arena-upload/pictures`, then the Studio connector's
   `upload_image` for each of the 16 files, one after the other, each exactly once. If one fails without an ID, say so before you try it
   again. Stop the server afterwards. Most of them are 2048 x 2048. If the tool shrinks them, say so. `WreckColor.png` has see-through
   parts on purpose (they say where the paint goes): check that the uploaded picture still has them, or say that you couldn't.
6. Close your window **without saving**. Write down the version number again. Take the plugin out of the folder.
7. Write `ids.txt`: one line for each, `MESH cottage_bone 123...` and `PICTURE WreckColor 123...`, with the names of the files without
   `.png`. Check that it has the 941 names of `names.txt`, 16 pictures and no ID twice. Commit it alone to a new branch
   `tmp/arena-upload-ids-3` and push it. No pull request.
8. Report both version numbers, the counts, how long it took, and anything that went wrong.
