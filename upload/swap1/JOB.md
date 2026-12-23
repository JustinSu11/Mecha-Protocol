# Swap 1: 106 remade parts of tier 7 and up into the shared place

106 parts, 216 models, 1,533 meshes. Every mesh is uploaded already, this job only places them. The parts are named in `swap1.txt`.

**Limits.** Never publish, never restore an old version, never "Download a Copy". Only one window may have the shared place open: if another one of ours still has it, wait. Never close a window that isn't ours.

1. **Before:** D33 in docs/HANDOFF.md on dev names the commit in the shared place: cfce3fed or newer is right. Danny's agent syncs again at 9 PM San Diego time, so **be saved and out of the place by 8:58 PM.** If step 5 isn't finished by 8:50 PM, don't save, close the place and report.
2. Take older upload and test plugins of ours out, then install `swap1.rbxmx`. It holds asset IDs only.
3. **Backup:** save the place to Roblox once and note the version number.
4. Run `swap.luau` (the names are filled in). The old models go to `ServerStorage.OldPartModels.BeforeRemakes`. Note what it prints.
5. Set the Workspace attribute `BuildKitModels = true` and wait for the end. Expect 216 models, no `KEPT` and no `FAILED`. If something fails: destroy the new models, move the old ones back, don't save, and report.
6. **Check before saving:** every name in the list has a model and a `Full` model in PartModels (the extra models at the end of the list, such as `WarBanner`, have no Full), each mesh has a size above 0, each model has a PrimaryPart, and the count in PartModels is the count before + the new ones - the moved ones.
7. Take the plugin out, check that `BuildKitModels` is gone, save once, note the version number. Close the place, so that the sync at 9 PM can start on time.
8. **Check the saved state** in a fresh open of the saved place, private Play test only, if there is time before 8:58 PM; otherwise after Danny's agent is done. Wait 10 seconds after each spawn.
   a. `check-models.luau` on the server and on a client, `LOAD = true` on the client if at least 8 GB of memory is free. Copy every line that starts with LOOK. Expected: only "parts that show as a plain block" and "effects that wait for their full model", both shorter than before.
   b. A mech of remade parts drives, turns, shoots and boosts for 5 minutes. One picture by day, one of the builder. No red lines from ShowpiecePlayer, FullSkin or PartBlock.
   c. The ten parts of the group `scratch`, from 100 to 200 studs, one picture each, every leg bends at the knee, fire each of the four weapons once.
   d. Shop > Extras > Looks: wear Blueprint, then Overgrown on the mech of remade parts, walk and fire once, one picture each. Only report, change nothing.
9. `upload/results/swap1/report.md`: backup version, saved version, counts, what the checks said, pictures. Push. Send me one message right after step 7 with the two version numbers, and one after step 8.
