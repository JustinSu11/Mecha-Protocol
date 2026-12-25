# Upload the 4 resource icons

Uploads the 4 pictures in `names.txt` (three of Scrap and one of XP) from the account that is signed in to Studio. Justin's own typed
message comes with the instructions of this job. **It runs in an empty local place, never in the shared place, and saves and publishes
nothing.** This branch is never merged. About 5 minutes, and nothing needs a click from Justin.

**He may be at the PC, so never use his mouse or keyboard:** open Studio from the command line (its window minimized if that works), read
Output from Studio's log file in `%LOCALAPPDATA%\Roblox\logs`, and close only the Studio window that you started, by its process id
with `CloseMainWindow()`. If it asks about saving, or doesn't close within a minute, end that process. That loses nothing.

1. A fresh folder: `git fetch origin tmp/resource-upload`, `git archive origin/tmp/resource-upload tmp-icons | tar -x -C <folder>`.
2. Check that drive C has at least 20 GB free, that at least 12 GB of memory are free, that **at most one** other Studio window is open
   besides Justin's own, and that mouse and keys were quiet for 3 minutes (`GetLastInputInfo`), because a new window takes the keyboard
   for a moment even when it starts minimized. If not, wait 5 minutes and look again, for up to 40 minutes, then report. Never close a
   window you didn't open.
3. Write down what is in `%LOCALAPPDATA%\Roblox\Plugins`, then copy `MechaResources.rbxmx` into it. It only runs in the empty place of this job.
4. Open `icons-upload.rbxlx` in a window of your own. Look Studio's path up instead of using an old one. The plugin starts by itself
   and prints `IMAGE <name> <asset ID>` for each picture, then `MECHA RESOURCES DONE, 0 failed`. It keeps the IDs, so if some fail, close
   your window, open it again, and it uploads only the missing ones. If Roblox refuses, or a prompt appears, stop and report the exact words.
5. Wait for `MECHA RESOURCES CHECKED`. Before it comes `LOADED <name> <status>` for each picture. Report the names without `Success` and go on.
6. Close your own window without saving, and take the plugin out of the folder.
7. Write `ids.txt` with the 4 `IMAGE` lines. Check that it has every name of `names.txt` and no ID twice. Commit it alone to a new
   branch `tmp/resource-ids` and push it. No pull request.
8. Report the count, the names without `Success`, how long it took, and anything that went wrong.
