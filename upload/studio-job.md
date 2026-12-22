# Studio job: five Forbidden showpieces, branch tmp/showpieces-upload

Justin's OK (typed 2026-12-22 04:26 UTC): "Upload the parts whose look I approved, now and later, plus the five fixed pictures for the arena and hangar. Swap out the old parts, save Dock 01 when it passes its test, and save it all in the shared place. Make a backup first and don't publish." This job is only about the five parts below. Justin approved their look on 2026-12-22 (11:17 and 11:45 UTC).
At 14:12 UTC Justin said that the two auto mode rules for this are in the settings: uploading our game assets and installing our upload plugin, and saving the shared place after a backup. If anything still asks for permission or gets refused, STOP, don't work around it, and report the exact step and the exact wording.

| Part | Plugin | Batch | Models | Picture |
| --- | --- | --- | --- | --- |
| Dead Stop, ram plate | MechaRamClock.rbxmx | ramclock | ForbiddenRamPlate2, ForbiddenRamPlate2Full | docs/models/ram-clock.jpg |
| The Other Side, shield | MechaMirror.rbxmx | mirror | ForbiddenShield2, ForbiddenShield2Full | docs/models/other-mirror.jpg |
| Unwritten, hover pad | MechaSpellbook.rbxmx | spellbook | ForbiddenHoverPad2, ForbiddenHoverPad2Full, RuneCircle, RuneFall | docs/models/spellbook-pad.jpg |
| Slow Burn, wheel | MechaVolcano.rbxmx | volcano | ForbiddenWheel2, ForbiddenWheel2Full | docs/models/volcano-wheel.jpg |
| Dead Star, thruster | MechaDeadStar.rbxmx | star | ForbiddenThruster2, ForbiddenThruster2Full | docs/models/star-thruster.jpg |

64 meshes, no pictures. All tests happen in a LOCAL copy. Never publish and never restore a version. "Download a Copy" isn't needed: a saved version is the backup.

A. Upload, the same way as the ice wolf
1. Take older upload plugins out of the Plugins folder. Put in the five from upload/.
2. Upload the meshes without changing the shared place. Write each `MESH ...` line to upload/results/mesh-ids.txt at once, and push that file to this branch after each part.

B. Test in a local copy with this branch's src (BuildKitModels = true)
3. Models: each has 6 meshes, and RuneCircle and RuneFall 2 each. The Full ones have bones. Several shades within one mesh must show, not one flat color.
4. For each part take a picture of the light and the full model from the camera of its docs/models picture, and put them side by side. Name every detail that is weaker than in that picture. Justin complained today that parts lost detail, so look closely.
5. For each part record 10 seconds from about 40 studs and 5 seconds from the player's camera. Also take one picture each on the front, a side, on top and underneath of a mech, and look at the mech from underneath for a hard white light spot, also with the ice wolf (ForbiddenBlink2). Checks for each part are in upload/checks/.
6. Paint the effects green once on each part, then reset them.
7. Aim over your own part: everything of it turns see-through together.
8. Speed with 32 mechs bunched together, 20 seconds each: one of each part per type of test (ram plate; shield whole; shield down; four hover pads; four wheels; two thrusters), and once without these parts. Target 60.
9. Push videos, pictures and results.txt to upload/results/ on this branch. STOP and report which parts pass. The thread looks at them and says which ones go on.

C. Only after the thread names the parts that passed
10. In the shared place save a version named "Backup before the five showpieces". Write down its number.
11. Put only the models of those parts into ReplicatedStorage.PartModels, from the tested copy. Touch nothing else. Check that ForbiddenEmp2(+Full) and ForbiddenBlink2(+Full) are still there.
12. Save a version, close, open it fresh, and check the models and their mesh counts. Take the upload plugins out of the Plugins folder. Report both version numbers and close Studio.
