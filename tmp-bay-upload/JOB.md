# Upload the last pieces of the new hangar and its yard

Justin approved the look of the new hangar bay (2026-12-24 08:21 UTC, his tap "Yes, use it") and that of the yard in its middle (11:22 UTC,
his tap "Yes, use it"). This uploads the 51 meshes in `names.txt` and the 3 pictures in `pictures`, from the account that is signed in to
Studio. His own typed yes for these uploads comes with the instructions of this job. **Without it, upload nothing and say so.** **It changes
nothing in any place: no edit, no save, no publish.** The branch is never merged.

Only go on when this session was told that it is its turn for the shared place.

1. A fresh folder: `git fetch origin tmp/bay-upload`, `git archive origin/tmp/bay-upload tmp-bay-upload | tar -x -C <folder>`.
2. Check that drive C has at least 20 GB free and that at most four other Studio windows are open. Otherwise stop and report. Look at all
   open Studio windows. If the shared place (125952188173765) is open in any of them, Justin's included, **stop and report**: a second
   window would close the first one. Never close a window you didn't open.
3. Copy `MechaBay2.rbxmx` into `%LOCALAPPDATA%\Roblox\Plugins`. It only does something in the shared place, and only uploads.
4. Open the shared place in a window of your own. Write down its version number. The plugin starts by itself. In Output it prints
   `MESH <name> <asset ID>` for each mesh and `MECHA BAY DONE, 0 failed` at the end. It keeps the IDs, so if it stops or some fail, close
   your window without saving, open it again, and it goes on with the missing ones. If a prompt appears or Roblox refuses an upload,
   stop and report the exact words.
5. Meanwhile the pictures: a small web server on 127.0.0.1 that serves only `tmp-bay-upload/pictures`, then the Studio connector's
   `upload_image` for each of the 3 files, one after the other, each exactly once. If one fails without an ID, say so before you try it
   again. Stop the server afterwards. If the tool shrinks pictures (they are 2048 x 2048), say so.
6. Close your window **without saving**. Write down the version number again. Take the plugin out of the folder.
7. Write `ids.txt`: one line for each, `MESH BayRoof1 123...` and `PICTURE yard_color 123...`. Check that it has the 51 names of
   `names.txt`, 3 pictures and no ID twice. Commit it alone to a new branch `tmp/bay-upload-ids-2` and push it. No pull request.
8. Report both version numbers, the counts, how long it took, and anything that went wrong.
