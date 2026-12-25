# Upload the two loading pictures

Uploads `pictures/LoadingJoin.png` and `pictures/LoadingHome.png` (1920 x 1080) from the account that is signed in to Studio. Justin typed
"Yes upload the two loading images" on 2026-12-25 at 18:18 UTC. Upload only these two: no edit, no save, no publish. This branch is never
merged. About 5 minutes, and nothing needs a click from Justin.

**Justin is using the PC, so never use the mouse or the keyboard, and don't take the focus:** open Studio from the command line with its window
minimized, and close only the window that you started, by its process id with `CloseMainWindow()`. If it asks about saving, or doesn't
close within a minute, end that process. That loses nothing.

1. A fresh folder: `git fetch origin tmp/loading-upload`, `git archive origin/tmp/loading-upload tmp-loading | tar -x -C <folder>`.
2. Check that drive C has at least 20 GB free, that at least 12 GB of memory are free, and that at most one other Studio window is open
   (the test window of the alpha thread). If one of these fails, open nothing and report the numbers.
3. Open `tmp-loading/empty.rbxlx`, an empty local place, in a window of your own. Look Studio's path up. The shared place isn't needed.
4. Point the Studio connector at your own window, and check that its ServerStorage has the folder `LoadingUpload`. Never run anything in
   another window. If you have to switch the connector's active window, switch it back at the end.
5. Start a small web server on 127.0.0.1 that serves only `tmp-loading/pictures`. Call the connector's `upload_image` for each of the two
   files, each exactly once. If one fails without an id, say so before you try it again. Stop the web server afterwards.
   If the tool refuses because the place is local, stop and report the exact words. Don't open the shared place by yourself.
6. In your own window, load both ids with `ContentProvider:PreloadAsync` and an ImageLabel, up to 4 minutes, because a new picture is
   checked first. Report the status of each, and its size if the connector can read it (1920 x 1080 is right).
7. Close your own window without saving.
8. Report the lines `PICTURE LoadingJoin <id>` and `PICTURE LoadingHome <id>`, the two statuses, and anything that went wrong.
