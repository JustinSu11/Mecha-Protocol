# Job 36: upload the pictures of the Kingpin film

Justin's yes: 2026-12-25 04:49:59 UTC, "You can upload the Kingpin film's pieces and the 10 gate numbers for the yard". This uploads the
film's 353 pictures (336 of the film, 17 `surface_*`) and 12 small meshes, `Pane` and 11 pieces for the film whose names end with `Wide`, to the account that is signed in to Studio. It costs no Robux and changes nothing
in any place: no edit, no save, no publish. The 257 other meshes are done. **Step A may run any time. Step B only after I wrote "go pictures".**
Drive C has at least 20 GB free and at most one other Studio window is open, otherwise wait and report. Never close a window you
didn't open, never touch RoomNoita. Nothing here needs Play, the front window, the mouse or the keyboard.

## A. Read only, 1 minute, uploads nothing
1. Empty `content\crate-film` of the Studio that is installed, then copy into it the 336 png of `crate-film/in/pictures` and the 17 png of
   `crate-film/in/upload/pictures`. Both from the newest commit.
2. Copy `crate-film/in/upload/KingpinPicturesUpload.rbxmx` into `%LOCALAPPDATA%\Roblox\Plugins`, open `KingpinPicturePlace-read.rbxlx`.
   It has to print 11 lines `MESH <name>Wide read, ...`, then `KINGPIN PICTURES READ, 353 of 353, nothing uploaded`. If it prints `KINGPIN STOPPED`, send me the exact words.
3. Close our window without saving, take the plugin out of the folder.

## B. After "go pictures", about 5 to 15 minutes
4. Take the pictures and the plugin from the newest commit again (some changed), then the same with `KingpinPicturePlace-upload.rbxlx`.
   It prints `MESH <name> <asset ID>` for 12 meshes first, then `PICTURE <name> <asset ID>` for each and `KINGPIN PICTURES DONE, 353 pictures, 353 new, 0 failed`. If Roblox says it was
   too fast, it waits by itself. At any other refusal it stops with Roblox's words: push them and tell me, don't try another way and
   don't change a setting. It keeps the IDs, so opening the place again goes on where it was.
5. Push the 12 `MESH` lines and every `PICTURE` line as `crate-film/out/upload/ids-pictures.txt`, close our window **without saving**, take the plugin out.
6. Report the counts, how long it took, and anything that went wrong.

## C. Right after B: how long the uploaded pictures take to come, 2 minutes
7. This only works once, because Studio keeps what it has loaded. Write down the bytes received by the network adapter
   (`Get-NetAdapterStatistics`), open `KingpinPicturePlace-load.rbxlx` with the same plugin, wait for `KINGPIN LOADED ... pictures in ... s`, and write
   down the bytes again. Push everything it printed and both numbers as `crate-film/out/upload/loading.txt`. Close our window without saving, take
   the plugin out.

## D. After "go pictures 2": the smaller pictures and the light ones for phones, about 20 minutes
Everything is a little smaller now, and phones get the large pictures at half the size. Same yes as above, free, no save, no publish, minimized.
8. Take the 379 pictures (362 + 17 `surface_*`) and the plugin from the newest commit into `content\crate-film` and the Plugins folder, then open
   `KingpinPicturePlace-upload.rbxlx`. The 365 IDs of the first round are built into the plugin (module `2`), so nothing goes up twice: only 284 are new, and
   it stops by itself before a 285th. It has to end with `KINGPIN PICTURES DONE, 379 pictures, 284 new, 0 failed`.
9. Push every `MESH` and `PICTURE` line it prints as `crate-film/out/upload/ids-pictures-2.txt`, at once, before you close anything.
10. Close our window without saving. Then open `KingpinPicturePlace-compare.rbxlx` with the same plugin and wait for `MEM2 DONE`, about 1 minute. This only works once,
    because Studio keeps what it has loaded. If the plugin lost its IDs because the window was ended hard, build the lines of `ids-pictures-2.txt` into module `2` for this
    test, but then leave its list of the 365 old ones as it is and only fill the setting, because the test picks the pictures that are NOT in module `2`.
11. Push the `MEM2` lines as `crate-film/out/upload/loading-2.txt`. Close our window without saving, take the plugin out, delete the pictures this job put into
    `content\crate-film`.
