# Studio job 2: the ten parts again, after the fixes

Same branch, same rules and same approval as [studio-job.md](studio-job.md): Justin said "All 10 parts are good" on 2026-12-22 at 19:09 UTC to a post that asked to upload, test and swap them, with a backup first and no publishing. The looks stay the approved ones. This round brings them closer to the approved pictures and makes them lighter. Never publish, never restore a version, never "Download a Copy". If anything asks for permission or is refused, STOP and report the exact step and wording.

What changed: browner rock on the mountain leg, warmer and stronger glows that also show in front of a bright sky, lamps that end before the body, a shell of light around the small world, and a lighter model on every mech (14 of the 24 models). The whole model is now called `<ID>Full` for all ten.

## A. Upload (97 meshes)
1. Put in upload/MechaScratchParts3.rbxmx (batch `scratch3`), and no other Mecha upload plugin.
2. Open the shared place until it says that every mesh is uploaded. Change and save nothing, and close it.
3. Push the MESH lines to upload/results-2/mesh-ids.txt.

## B. Test in the local copy, with this branch's newest `src`
4. Start from the local copy of the last test. Delete the 21 models of batch scratch2 from its PartModels, and set BuildKitModels = true. Expect 24 models and 205 meshes, no KEPT and no FAILED line.
5. **Speed first**, the same way as last time: the same mechs, camera, 32 of them, two runs of 20 seconds each, triangles and draw calls.
   a. as it is
   b. the same mechs with the OLD models of these ten names (the ones you moved to BeforeScratch1), so that we know whether the swap makes the game slower than today. Say which of the ten had no old model
   c. as it is, with the Studio windows and heavy programs that YOU started closed. Don't close programs of Justin's. Note which ones run
   Target 60. If (a) is under 58, also measure it with CastShadow off on all meshes of the ten parts, and with Showpieces' MOST_PLAIN at 4 instead of 8 (only in the running test, don't change the files), so that we know what costs most.
6. **Pictures by day** of all ten, same cameras as last time, next to upload/pictures/: approved | last test | now. Check the mountain leg's rock, the railgun's wide purple disc, the shell of light around the small world, the orange rays of the sunrise leg, the shield's rays, the cannon and the elephant's lamps. Too strong is a fault too: nothing may hide the shape of the part or look like a solid disc.
7. The bright spots on the body: small world leg, cannon, shield, flak.
8. One video of 10 seconds for each part, up close, and one that walks from 30 to 400 studs away from a mech with five of them: no visible jump in shape when the light model takes over.
9. Fade the railgun in front of the crosshair: the small lightning between its rails has to fade too.
10. Push everything to upload/results-2/ with results.txt. Take the plugin out, keep the local copy, say that Studio is free, and report. Don't start part C of studio-job.md.

Justin has a Studio window of their own open. Leave it alone: don't close it, don't type into it, and make sure that every command goes to the window that you opened. Say in results.txt that it was open while you measured.
