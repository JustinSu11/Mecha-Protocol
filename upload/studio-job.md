# Studio job: second test of the five Forbidden showpieces, branch tmp/showpieces-upload-2

The first test (upload/results/results.txt on your branch) found the points below, and this branch has the fixes. The same rules as before: Justin's OK from 2026-12-22 04:26 UTC for these five parts, never publish, never restore a version, and STOP with the exact wording if anything asks for permission or gets refused.

**Nothing gets uploaded this time.** The plugins in upload/ rebuild the models from the 64 meshes that are already on Roblox, with warmer colors. If a plugin wants to upload a mesh, STOP and report it.

A. Local copy, this branch's src (BuildKitModels = true)
1. Put the five new plugins into the Plugins folder and build the models again in the local copy, over the ones from the first test.
2. Ram plate: up close the full model appears, the clock ticks once a second, and steam, sparks and the red light on the gears can be seen. 10 seconds of video from about 40 studs, on the front and on a side.
3. Shield: a little dark smoke shows around the edge and doesn't hide the mirror. The motes can be seen. The light model's ring is green, not yellow. 10 seconds of video.
4. Hover pad: no hard light spots on the mech with a pad on each side, on top and underneath. The ground under the pad still gets a little light. While aiming over the pad, its hanging runes and circle fade with it and come back after. The other pads keep theirs. Paper and brass look like the picture.
5. Wheel: a mech with four wheels, two of them made with the builder's mirror. On BOTH sides the arm is between the wheel and the mech, and the open side with the lava looks outward, in the light and in the full model, also while driving forward and back and while a wheel changes between the two. All wheels roll the way the mech drives. Embers and a little smoke rise on the outer side. The rock is dark brown-grey, not blue. 10 seconds of video while it drives, from both sides.
6. Star thruster: no bright spot on the wall at the mount, on the front, a side, on top and underneath. The gold is gold and the star runs from dark red to pale yellow in the light model too.
7. New compare-<part>.jpg for each part: the docs/models picture on top, light and full in Studio below, same camera. Name what still differs.
8. Speed, 32 mechs bunched, 20 seconds: ram plate, four wheels, shield, and once without. Target 60.
9. Push videos (shrunk), pictures and results.txt to upload/results-2/ on your branch. STOP and report which parts pass. Leave the test place open: the saving in the shared place comes next, once the thread names the parts.

B. Only after the thread names the parts that passed
10. In the shared place save a version named "Backup before the five showpieces". Write down its number.
11. Put only the models of those parts into ReplicatedStorage.PartModels, from the tested copy. Touch nothing else. Check that ForbiddenEmp2(+Full) and ForbiddenBlink2(+Full) are still there.
12. Save a version, close, open it fresh, and check the models and their mesh counts. Take the upload plugins out of the Plugins folder. Report both version numbers and close Studio.
