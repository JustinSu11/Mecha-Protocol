# Upload the last pieces of the new hangar

Justin approved the new hangar bay on 2026-12-24 (08:21 UTC, his tap "Yes, use it", and 09:22 UTC in his own words: "Yes its good but show me it
again please", his answer to whether its pieces may be uploaded). This uploads the 27 meshes in `names.txt`, no pictures, from the
account that is signed in to Studio. **It changes nothing in any place: no edit, no save, no publish.** The branch is never merged.

Only go on when this session was told that it is its turn for the shared place.

1. A fresh folder: `git fetch origin tmp/bay-upload`, `git archive origin/tmp/bay-upload tmp-bay-upload | tar -x -C <folder>`.
2. Look at all open Studio windows. If the shared place (125952188173765) is open in any of them, Justin's included, **stop and report**:
   a second window would close the first one. Never close a window you didn't open.
3. Copy `MechaBay2.rbxmx` into `%LOCALAPPDATA%\Roblox\Plugins`. It only does something in the shared place, and only uploads.
4. Open the shared place in a window of your own. Write down its version number. The plugin starts by itself. In Output it prints
   `MESH <name> <asset ID>` for each mesh and `MECHA BAY DONE, 0 failed` at the end. It keeps the IDs, so if it stops or some fail, close
   your window without saving, open it again, and it goes on with the missing ones. If a prompt appears or Roblox refuses an upload,
   stop and report the exact words.
5. Close your window **without saving**. Write down the version number again. Take the plugin out of the folder.
6. Write `ids.txt`: one line for each, `MESH DoorLeafA 123...`. Check that it has the 27 names of `names.txt` and no ID twice. Commit it alone
   to a new branch `tmp/bay-upload-ids-2` and push it. No pull request.
7. Report both version numbers, the count, how long it took, and anything that went wrong.
