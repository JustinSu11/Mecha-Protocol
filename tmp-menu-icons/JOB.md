# Upload the 21 menu pictures

Uploads the 21 pictures in `names.txt` from the account that is signed in to Studio: the icons of the Leaderboard and the settings,
the Scrap gear, the five kinds of parts, the twelve level borders and the shirt of the outfit editor. Justin's own typed yes for them
comes with the instructions of this job (2026-12-25 03:15 UTC, it names the icons). **Without it, upload nothing and say so.** **It changes nothing in
any place: no edit, no save, no publish.** This branch is never merged.

Only go on when this session was told that it is its turn for the shared place. About 10 minutes, most of it opening the place. Nothing
needs a click from Justin. **He may be at the PC, so never use his mouse or keyboard:** open Studio from the command line (its window
minimized if that works), read Output from Studio's log file in `%LOCALAPPDATA%\Roblox\logs`, and close only the Studio window that you
started, by its process id with `CloseMainWindow()`. If it asks about saving, or doesn't close within a minute, end that process. That
loses nothing, because this job changes nothing in the place.

1. A fresh folder: `git fetch origin tmp/menu-icons-upload`, `git archive origin/tmp/menu-icons-upload tmp-menu-icons | tar -x -C <folder>`.
2. Check that drive C has at least 20 GB free, that at least 10 GB of memory are free, and that at most one other Studio window is open.
   Otherwise stop and report. Look at all open Studio windows. If the shared place (125952188173765) is open in any of them, Justin's
   included, **stop and report**: a second window would close the first one. Never close a window you didn't open.
3. Look into `%LOCALAPPDATA%\Roblox\Plugins` and write down what is there. Then copy `MechaMenuIcons.rbxmx` into it. It only does
   something in the shared place, and only uploads.
4. Open the shared place in a window of your own. Studio was updated on 2026-12-24, so look its path up instead of using an old one.
   Write down the place's version number. The plugin starts by itself. In Output it prints `IMAGE <name> <asset ID>` for each picture and
   `MECHA MENU ICONS DONE, 0 failed`, in about a minute. It keeps the IDs, so if some fail, close your Studio window, open it
   again, and it uploads only the missing ones. If it had to be ended, compare with the IDs in the log first: nothing goes up twice. If a prompt appears or Roblox refuses an upload, stop and report the exact words.
5. Wait for `MECHA MENU ICONS CHECKED`. Before it comes one line `LOADED <name> <status>` for each picture. `Success` means that Roblox
   hands the picture out. Anything else may only mean that Roblox is still checking it, so report those names and go on.
6. Close your own Studio window, **without saving**. Write down the version number again. Take the plugin out of the folder.
7. Write `ids.txt` with the 21 `IMAGE` lines. Check that it has every name of `names.txt` and no ID twice. Commit it alone to a new
   branch `tmp/menu-icons-ids` and push it. No pull request.
8. Report both version numbers, the count, the names without `Success`, how long it took, and anything that went wrong.
