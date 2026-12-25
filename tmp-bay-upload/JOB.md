# Upload the ten digits over the gates of the yard (about 5 minutes)

At the lowest graphics levels the numbers over the gates are gone, because Roblox draws nothing that starts more than 500 studs away. These
ten small meshes (576 triangles together) are the same digits with a box around the whole hangar, so they show from everywhere. They belong
to the hangar and yard whose look Justin approved on 2026-12-24 (08:21 and 11:22 UTC) and whose upload he approved in his own typed words on
2026-12-25 at 03:15 UTC. His typed words come with the instructions of this job. **Without them, upload nothing and say so.**
**It changes nothing in any place: no edit, no save, no publish.** The branch is never merged.

Only go on when this session was told that it is its turn for the shared place.

1. A fresh folder: `git fetch origin tmp/bay-upload-3`, `git archive origin/tmp/bay-upload-3 tmp-bay-upload | tar -x -C <folder>`.
2. Check that drive C has at least 20 GB free. Look at all open Studio windows. If the shared place (125952188173765) is open in any of
   them, Justin's included, **stop and report**: a second window would close the first one. Never close a window you didn't open.
3. Copy `MechaBay3.rbxmx` into `%LOCALAPPDATA%\Roblox\Plugins`. It only does something in the shared place, and only uploads.
4. Open the shared place in a window of your own. Write down its version number. The plugin starts by itself. In Output it prints
   `MESH <name> <asset ID>` for each mesh and `MECHA BAY DONE, 0 failed` at the end. If a prompt appears or Roblox refuses an upload,
   stop and report the exact words.
5. Close your window **without saving**. Write down the version number again. Take the plugin out of the folder.
6. Write `ids.txt` with ten lines such as `MESH YardFar0 123...`. Check that it has the ten names of `names.txt` and no ID twice. Commit it
   alone to a new branch `tmp/bay-upload-ids-3` and push it. No pull request.
7. Report both version numbers, the count, and anything that went wrong.
