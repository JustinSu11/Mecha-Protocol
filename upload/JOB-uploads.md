# Uploads for all four remake groups, one window

One Studio window on this PC opens the shared place and uploads every group's meshes there, one group after another. Upload only: save nothing, change nothing in the place, never publish, never restore a version, never use "Download a Copy". Leave plugins alone that are not from these groups. Another open window with the shared place makes Roblox close the first one, so check before opening. If somebody else has it open, wait and say so.

Order (plugin, batch name). Each folder has a job file with the counts:
1. `upload/specials/special1.rbxmx`, `special1`: JunkDrone, JunkMissile, JunkRepairBeam, JunkSeeker. 8 models, 48 meshes.
2. `upload/defense/MechaDefense1.rbxmx`, `defense1`: 96 meshes.
3. `upload/movement/MechaRemakes4.rbxmx`, `remake4`: 212 meshes. Has the Junk reverse-joint and skate leg.
   Report here: the Junk models that replace plain blocks are up.
4. `upload/guns/MechaGuns1.rbxmx`, `guns1`: 96 meshes.
5. `upload/movement/MechaRemakes3.rbxmx`, `remake3`: 96 meshes.
6. `upload/specials/special2.rbxmx`, `special2`: 40 models, 240 meshes.
7. `upload/defense/MechaDefense2.rbxmx`, then 3, then 4 (`defense2` and so on).
8. `upload/guns/MechaGuns2.rbxmx`, 3, 4 and 5 (`guns2` and so on), then `upload/specials/special3.rbxmx`, `special3`: 20 parts, 40 models.
9. `upload/specials/special1b.rbxmx`, `special1b`: JunkDrone and JunkMissile again (far-away version fixed), 4 models, 24 meshes. The lines of these two replace the ones in special1.txt.
10. `upload/movement/MechaRemakes5.rbxmx`, `remake5`: 192 meshes (JOB-3.md).
11. `upload/movement/MechaRemakes6.rbxmx`, `remake6` (JOB-4.md).
12. Then `git fetch` this branch and take what is new.

The mech looks group may need the shared place for about 10 minutes. When you are told so, close the window without saving, wait, and go on where you stopped.
No playtest and no other heavy work in this window: an FPS job measures next to it.

For each group:
- Take the last group's plugin out of the Plugins folder, put this one in, restart Studio with the shared place open and wait for "every mesh is uploaded".
- Write all its `MESH ...` lines to `tmp/mesh-ids/<batch>.txt` on your own branch, compare the number with the counts, push at once and report the branch. The groups wait for these files.
- If the run stops, open the place again: the plugin goes on where it stopped. If a mesh is refused, write down its name and the message and go on.

At the end take the plugins out and close the window without saving.
