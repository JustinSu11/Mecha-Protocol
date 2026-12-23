# Uploads for all four remake groups, one window

One Studio window on this PC opens the shared place and uploads every group's meshes there, one group after another. Upload only: save nothing, change nothing in the place, never publish, never restore a version, never use "Download a Copy". Leave plugins alone that are not from these groups. Another open window with the shared place makes Roblox close the first one, so check before opening. If somebody else has it open, wait and say so.

Order (folder, plugin, batch name):
1. `upload/specials/special1.rbxmx`, batch `special1`: JunkDrone, JunkMissile, JunkRepairBeam, JunkSeeker. 8 models, meshes in counts1.txt.
2. The defense group's JunkBlink and JunkEmp, when their folder is there.
3. The movement group's JunkReverseLeg and JunkSkateLeg, when their folder is there.
4. `upload/guns/MechaGuns1.rbxmx`, batch `guns1`: 16 models, 96 meshes.
5. `upload/specials/special2.rbxmx`, batch `special2`: 20 parts, 40 models, meshes in counts2.txt.
6. Later groups in the order they arrive. `git fetch` this branch after each one and look for new folders.

For each group:
- Take the last group's plugin out of the Plugins folder, put this one in, restart Studio with the shared place open and wait for "every mesh is uploaded".
- Write all its `MESH ...` lines to `tmp/mesh-ids/<batch>.txt` on your own branch, compare the number with the counts, push at once and report the branch. The groups wait for these files.
- If the run stops, open the place again: the plugin goes on where it stopped. If a mesh is refused, write down its name and the message and go on.

At the end take the plugins out and close the window without saving.
