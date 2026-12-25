# Upload the 13 level border pictures

Uploads the 13 pictures in `names.txt` (twelve level borders and a star) from the account that is signed in to Studio. Justin's own typed
message comes with the instructions of this job. **It runs in an empty local place, never in the shared place, and saves and publishes
nothing.** This branch is never merged. About 5 minutes, and nothing needs a click from Justin.

**He may be at the PC, so never use his mouse or keyboard:** open Studio from the command line (its window minimized if that works), read
Output from Studio's log file in `%LOCALAPPDATA%\Roblox\logs`, and close only the Studio window that you started, by its process id
with `CloseMainWindow()`. If it asks about saving, or doesn't close within a minute, end that process. That loses nothing.

1. A fresh folder: `git fetch origin tmp/borders-upload`, `git archive origin/tmp/borders-upload tmp-borders | tar -x -C <folder>`.
2. Check that drive C has at least 20 GB free, that at least 10 GB of memory are free, and that **at most one** other Studio window is
   open. If two are open, wait 5 minutes and look again, for up to 40 minutes, then report. Never close a window you didn't open.
3. Write down what is in `%LOCALAPPDATA%\Roblox\Plugins`, then copy `MechaBorders.rbxmx` into it. It only runs in the empty place of this job.
4. Open `borders-upload.rbxlx` in a window of your own. Look Studio's path up instead of using an old one. The plugin starts by itself
   and prints `IMAGE <name> <asset ID>` for each picture, then `MECHA BORDERS DONE, 0 failed`. It keeps the IDs, so if some fail, close
   your window, open it again, and it uploads only the missing ones. If Roblox refuses, or a prompt appears, stop and report the exact words.
5. Wait for `MECHA BORDERS CHECKED`. Before it comes `LOADED <name> <status>` for each picture. Report the names without `Success` and go on.
6. Close your own window without saving, and take the plugin out of the folder.
7. Write `ids.txt` with the 13 `IMAGE` lines. Check that it has every name of `names.txt` and no ID twice. Commit it alone to a new
   branch `tmp/borders-ids` and push it. No pull request.
8. Report the count, the names without `Success`, how long it took, and anything that went wrong.
