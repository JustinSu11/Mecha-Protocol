# Swap 3: the last remade parts into the shared place

34 parts, 37 models, 202 meshes. Every mesh is uploaded already, this job only places them. The parts are named in `swap3.txt`.

**Limits.** Never publish, never restore an old version, never "Download a Copy". Only one window may have the shared place open: if another one still has it, wait. Never close a window that isn't ours. **The save has to be done by 11:05 PM San Diego time.** If that can't work, change nothing and report.

1. **Before:** the extra sync by Danny's agent is saved, all scripts match dev e603bf04 (Studio may still say version 358). Check that `ReplicatedStorage.Shared.Specials` has `ForbiddenRepairBeam` and `ForbiddenSeeker`. If they are missing, stop and tell me.
2. Take older upload and test plugins of ours out, then install `swap3.rbxmx`. It holds asset IDs only.
3. **Backup:** save the place to Roblox once and note the version number.
4. Run `swap.luau`. The old `ForbiddenBlade` is a model of 74 pieces without a mesh, it moves away like the others. The old models go to `ServerStorage.OldPartModels.BeforeRemakes3`. Note what it prints.
5. Set the Workspace attribute `BuildKitModels = true` and wait for the end. Expect 37 models, no `KEPT` and no `FAILED`. If something fails: destroy the new models, move the old ones back, don't save, and report.
6. **Check before saving:** every name in the list has a model in PartModels, ForbiddenBlade, ForbiddenSeeker and ForbiddenRepairBeam also a `Full` model, no part of tiers 1 to 6 has one, each mesh has a size above 0, each model has a PrimaryPart, no name exists twice, and the count is the count before + the new ones - the moved ones.
7. Take the plugin out, check that `BuildKitModels` is gone, save once, note the version number, close the place. Send me one message with the two version numbers and the counts.
8. **Check the saved state** when I tell you to, not before, because another thread looks at the place first. In a fresh open, private Play test only, no save: `check-models.luau` on the server and on a client (without `LOAD`), then fire one cannon, one machine gun and one flak gun of tiers 1 to 6, hit once with a blade, and use ForbiddenBlade, ForbiddenSeeker and ForbiddenRepairBeam once each. One picture of each of those three.
9. `upload/results/swap3/report.md`, push, close the place, and send me one message.
