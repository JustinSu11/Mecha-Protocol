# Flying parts: upload 304 meshes, nothing else

12 rotors, 12 wings and the mirrored wings for the left side: 54 models, 304 meshes, all with new names. This job only uploads. It changes and saves nothing in the shared place, which holds a version that waits for Justin. Putting the models in is a later job (`JOB-SWAP.md`), on another day's word.

**Never save the shared place, never publish, never restore a version, never "Download a Copy".**

1. Before you open a window: drive C has at least 20 GB free, at most four other Studio windows are open, and none of them has the shared place open (a second one makes Roblox close the first). Otherwise wait 5 minutes and look again, at most four times, then report. Don't touch other windows or other plugins.
2. `git fetch origin tmp/flying-playtest` and take `tmp-flying/upload/` from it into a new temp folder.
3. One plugin at a time: `flying1a` (rotors, 100 meshes), `flying1b` (wings, 102), `flying1c` (left wings, 102). For each: unpack `<name>.rbxmx.gz` into `%LOCALAPPDATA%\Roblox\Plugins`, open the shared place in your own Studio window, wait for "every mesh is uploaded" and copy all its `MESH <model>.<channel> <asset ID>` lines. Then close the window **without saving** and take the plugin out. If a run stops, open the place again: it goes on where it stopped. If a mesh is refused, note its name and the message and go on.
4. Put all `MESH` lines into `tmp-flying/upload/ids.txt` (304 different names). Commit only that file on top of `origin/tmp/flying-playtest` and push it to `tmp/flying-playtest`. Push after each plugin, so nothing gets lost.
5. Check that no `flying` plugin is left in the Plugins folder and that your window is closed.

Report: how many meshes went up per plugin, refused ones with their message, and that the place was not saved.
