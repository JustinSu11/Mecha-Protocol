# Swap 2: the rest of the remade parts into the shared place

121 parts, 164 models, 1,210 meshes. Every mesh is uploaded already, this job only places them. The parts are named in `swap2.txt`.

**Limits.** Never publish, never restore an old version, never "Download a Copy". Only one window may have the shared place open: if another one of ours still has it, wait. Never close a window that isn't ours.

1. **Before:** the final sync by Danny's agent has to be done. It is: version 354 has the scripts of dev 23c62773. Check that the place shows version 354 or newer.
2. Take older upload and test plugins of ours out, then install `swap2.rbxmx`. It holds asset IDs only.
3. **Backup:** save the place to Roblox once and note the version number.
4. Run `swap.luau` (the names are filled in). The old models go to `ServerStorage.OldPartModels.BeforeRemakes2`. Note what it prints. The parts of tiers 1 to 6 have no Full model, and an old Full of those names has to be gone from PartModels after this step.
5. Set the Workspace attribute `BuildKitModels = true` and wait for the end. Expect 164 models, no `KEPT` and no `FAILED`. If something fails: destroy the new models, move the old ones back, don't save, and report.
   The twelve punching arms are the parts with `Fist` in their name. Each also has a `<ID>Left` model, and from tier 7 up a `<ID>LeftFull` one. All twelve have to be in, or none: the code turns every fist into an arm at once.
6. **Check before saving:** every name in the list has a model in PartModels, every part of tier 7 and up also a `Full` model, each mesh has a size above 0, each model has a PrimaryPart, no name exists twice, and the count in PartModels is the count before + the new ones - the moved ones.
7. Take the plugin out, check that `BuildKitModels` is gone, save once, note the version number. Send me one message with the two version numbers and the counts.
8. **Check the saved state** in a fresh open of the saved place, private Play test only. Wait 10 seconds after each spawn.
   a. `check-models.luau` on the server and on a client, on the client without `LOAD`. Copy every line that starts with LOOK. Expected: no plain blocks, and at most ForbiddenBlade, ForbiddenSeeker and ForbiddenRepairBeam under the effects that wait for their full model. List which guns and blades of tiers 1 to 6 still show an old model (their upload comes later).
   b. One mech of tiers 1 to 6 parts and one of tier 7 and up drive, turn, shoot and boost for 3 minutes each. One picture by day of each, one of the builder. No red lines from ShowpiecePlayer, FullSkin or PartBlock.
   c. What is left from swap 1: GodArchSpiderLeg, ForbiddenSpiderLeg2 and ColossusQuadLeg walk, one picture each. Walk and fire once in the looks Blueprint and Overgrown.
   d. A mech with a punching arm on each side: both arms point the right way, hold still, and punch once. One arm of tier 1 to 6 and one of tier 7 and up.
   e. Fire a missile launcher, a drone and a cannon of tier 7 and up once each: the shot leaves the gun, not the body.
9. `upload/results/swap2/report.md`: backup version, saved version, counts, what the checks said, pictures. Push, close the place, and send me one message.
