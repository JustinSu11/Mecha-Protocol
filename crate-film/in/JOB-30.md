# Job 30: upload the pieces of the Kingpin film (starts when the crate thread writes "go upload")

Justin's yes: 2026-12-25 04:49:59 UTC, "You can upload the Kingpin film's pieces and the 10 gate numbers for the yard". This uploads the
film's pieces, 257 meshes and 81 pictures, to the account that is signed in to Studio. It costs no Robux. **It needs no window of the
shared place and changes nothing in any place: no edit, no save, no publish.** The gate numbers are another thread's job.
Everything runs in an empty local place of our own, `upload/KingpinUploadPlace.rbxlx`. The plugin runs only there.

1. Drive C has at least 20 GB free and at most one other Studio window is open. Otherwise wait and report. Never close a window you
   didn't open. Nothing here needs Play, the front window, the mouse or the keyboard.
2. Copy `upload/KingpinFilmUpload.rbxmx` into `%LOCALAPPDATA%\Roblox\Plugins`, then open `KingpinUploadPlace.rbxlx`. The plugin starts by
   itself. It prints `MESH <name> <asset ID>` for each mesh and `KINGPIN MESHES DONE, 257 meshes, 0 failed` at the end. When Roblox
   says it was too fast, it waits as long as Roblox says. At any other refusal it uploads no more and prints `KINGPIN STOPPED` with the
   exact words: push them and tell me, don't try another way and don't change a setting. It keeps the IDs, so opening the place again
   goes on where it was. It tries `CreatePlatformContentAsync` first and `CreateAssetAsync` only if this Studio doesn't have the first.
3. **Meanwhile one picture, to see its size.** A small web server on 127.0.0.1 that serves only the picture folders, then the Studio
   connector's `upload_image` for `pictures/land-1.png`, which is final whatever else changes. In the same local place put it on an ImageLabel of 1000 x 1000 with
   `ImageRectSize` 678 x 308 and `ImageRectOffset` 2, 2: it has to show ONE whole sharp picture of the fire, not a piece of four. Push a
   screenshot as `crate-film/out/upload/size.png` and tell me before the other pictures. If the tool shrinks pictures, stop there.
4. The other pictures, one after the other, each exactly once: first the 17 in `upload/pictures` (`surface_*`), then, only when I wrote
   that the recording looks right, the film's pictures in `pictures`. `chart.png` and `crater-dark.png` stay out, so there are 64 with
   `land-1`. If one fails without an ID, say so before you try it again.
5. Close your window **without saving**, take the plugin out of the folder, stop the server.
6. `ids.txt`: `MESH Slab0T 123...` and `PICTURE land-1 123...`, one line each, no ID twice. Push it as `crate-film/out/upload/ids.txt`.
7. Report the counts, how long it took, and anything that went wrong.
