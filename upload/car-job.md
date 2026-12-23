# Studio job: the dance car's model (12 meshes), after tonight's publish and only when the thread says go

Justin approved the look of the finished car ("Yeah thats cool", 2026-12-23 00:55 UTC, the answer to "does the finished dance car look good to upload?"). Danny's agent said yes to all seven questions too. His standing OK of 2026-12-22 04:26 UTC covers upload and save of looks he approved, with a backup first and without publishing.

Rules as in studio-job.md: own Studio window, never another job's plugin, no "Download a Copy", never publish, never restore a version. If something is refused, stop and report the exact wording.

## A. Upload
1. Look into the Plugins folder. If another job's upload plugin is there, wait up to 10 minutes, then stop and report. Put in DanceCar1.rbxmx (batch `dancecar1`).
2. The shared place can only be open in one window on this PC, so do this only when the thread says that it is free. Open it, wait for "every mesh is uploaded", close it without saving.
3. Write the 12 `MESH DanceCarLook....` lines to tmp/mesh-ids/dancecar1.txt and push them.

## B. Local test
4. New local place: code-ride.rbxl in the same local map as before. Set the Workspace attribute BuildKitModels = true. Expect ReplicatedStorage.LookModels.DanceCar with 12 meshes, no KEPT and no FAILED. Take the plugin out.
5. Call the train. The car is the drawn model: red plates, brass rails, lattice frame, speakers, strings of lamps. Wheels touch the floor, nothing faces the wrong way: the DJ desk and the speakers are at the back, the tow eyes in front.
6. "THE GETAWAY" stands on the dark plate on both sides, not mirrored, and is easy to read while the light beams move. The glowing tiles fill the recess and end level with the deck. Dancers stand on them, the owner stands behind the desk on the stage and not inside it.
7. Shop, Extras, Train: both cards show the model. How long until they show, and does the page still scroll smoothly in the phone emulator?
8. Part E of ride-test.md in the same playtest.
9. FPS over 20 seconds with the train in view and without it.

Then stop and report with stills. The thread looks at them.

## C. Save, only after the thread says it passed
10. Version "Backup before the dance car". Open the newest live version. Add only DanceCar into ReplicatedStorage.LookModels. The two looks there stay as they are. Save, close, report both version numbers.
