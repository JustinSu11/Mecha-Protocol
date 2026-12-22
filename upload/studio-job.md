# Studio job: save the five Forbidden showpieces, branch tmp/showpieces-upload-2

All five passed the second test: ForbiddenRamPlate2, ForbiddenShield2, ForbiddenHoverPad2, ForbiddenWheel2 and ForbiddenThruster2. Justin's OK from 2026-12-22 04:26 UTC covers it ("swap out the old parts ... save it all in the shared place. Make a backup first and don't publish"), and the rule for saving after a backup is in the settings since 14:12 UTC. Never publish and never restore a version. If anything asks for permission or gets refused, STOP and report the exact step and wording.

1. In the local copy: fetch this branch again. Only MechaRamClock.rbxmx and MechaDeadStar.rbxmx changed (redder iron and gold, warmer hull). Build those four models again. Nothing gets uploaded.
2. One picture each of the ram plate and the thruster next to the one from the last test, and one of the wheel with its smoke, which is thicker in the code now. A difference in color is no reason to stop, a missing or broken model is.
3. Shared place: save a version named "Backup before the five showpieces". Write down its number.
4. Put only these 12 models into ReplicatedStorage.PartModels, from the local copy: the five parts, their Full models, RuneCircle and RuneFall. Touch nothing else. ForbiddenEmp2, ForbiddenEmp2Full, ForbiddenBlink2 and ForbiddenBlink2Full must still be there.
5. Save a version, close, open it fresh, and check that all 12 are there: 6 meshes in each part, 2 in RuneCircle and RuneFall, and bones in the Full ones.
6. Take the upload plugins out of the Plugins folder and close Studio, the test copy too.
7. Push the pictures to upload/results-3/ and report both version numbers.
