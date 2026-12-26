# Job 36: upload the pictures of the Kingpin film

Justin's yes: 2026-12-25 04:49:59 UTC, "You can upload the Kingpin film's pieces and the 10 gate numbers for the yard". This uploads the
film's 346 pictures (329 of the film, 17 `surface_*`) and one small mesh, `Pane`, to the account that is signed in to Studio. It costs no Robux and changes nothing
in any place: no edit, no save, no publish. The 257 other meshes are done. **Step A may run any time. Step B only after I wrote "go pictures".**
Drive C has at least 20 GB free and at most one other Studio window is open, otherwise wait and report. Never close a window you
didn't open, never touch RoomNoita. Nothing here needs Play, the front window, the mouse or the keyboard.

## A. Read only, 1 minute, uploads nothing
1. Empty `content\crate-film` of the Studio that is installed, then copy into it the 329 png of `crate-film/in/pictures` and the 17 png of
   `crate-film/in/upload/pictures`. Both from the newest commit.
2. Copy `crate-film/in/upload/KingpinPicturesUpload.rbxmx` into `%LOCALAPPDATA%\Roblox\Plugins`, open `KingpinPicturePlace-read.rbxlx`.
   It has to print `KINGPIN PICTURES READ, 346 of 346, nothing uploaded`. If it prints `KINGPIN STOPPED`, send me the exact words.
3. Close our window without saving, take the plugin out of the folder.

## B. After "go pictures", about 5 to 15 minutes
4. Take the pictures and the plugin from the newest commit again (some changed), then the same with `KingpinPicturePlace-upload.rbxlx`.
   It prints `MESH Pane <asset ID>` first, then `PICTURE <name> <asset ID>` for each and `KINGPIN PICTURES DONE, 346 pictures, 346 new, 0 failed`. If Roblox says it was
   too fast, it waits by itself. At any other refusal it stops with Roblox's words: push them and tell me, don't try another way and
   don't change a setting. It keeps the IDs, so opening the place again goes on where it was.
5. Push the `MESH` line and every `PICTURE` line as `crate-film/out/upload/ids-pictures.txt`, close our window **without saving**, take the plugin out.
6. Report the counts, how long it took, and anything that went wrong.
