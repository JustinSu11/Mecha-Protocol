# Uploads for all four remake groups, one window

One Studio window on this PC opens the shared place and uploads every group's meshes there, one group after another. Upload only: save nothing, change nothing in the place, never publish, never restore a version, never use "Download a Copy". Leave plugins alone that are not from these groups. Another open window with the shared place makes Roblox close the first one, so check before opening. If somebody else has it open, wait and say so.

**Only tier 7 and up** (Warlord, Colossus, Cataclysm, Extinction, God, Forbidden). Justin turned down the remakes of tiers 1 to 6.
Order (plugin, batch name):
1. `upload/guns/MechaGuns7a.rbxmx`, `guns7a`: 144 meshes.
2. `upload/guns/MechaGuns7b.rbxmx`, `guns7b`: 96 meshes.
3. `upload/specials/special7.rbxmx`, `special7`: 18 parts, 36 models (ColossusDrone and ColossusMissile are already up from special2).
4. `upload/defense/MechaDefense7a.rbxmx`, then `MechaDefense7b.rbxmx`: batches and counts in `upload/defense/JOB-defense7.md` (116 and 132 meshes).
5. `upload/movement/move7.rbxmx`, `move7`: 5 parts, 10 models (the other movement parts of tier 7 and up are already up).
6. Then `git fetch` this branch and take what is new: four hover parts, punching arms and more follow.

For each group:
- Take the last group's plugin out of the Plugins folder, put this one in, restart Studio with the shared place open and wait for "every mesh is uploaded".
- Write all its `MESH ...` lines to `tmp/mesh-ids/<batch>.txt` on your own branch, compare the number with the counts, push at once and report the branch. The groups wait for these files.
- If the run stops, open the place again: the plugin goes on where it stopped. If a mesh is refused, write down its name and the message and go on.

At the end take the plugins out and close the window without saving.
