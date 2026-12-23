# Six lower-tier arms (package 9a), then the speed check of all arms

Same rules as in `JOB.md`: only a LOCAL copy, one Studio window of yours, never the shared place, never publish, never restore a version, don't touch windows that other jobs opened, take pictures of the Studio window only.

**Get ready now, before the package is there:** update your worktree of `feat/punching-arms` to 796c2ef8 or newer (it has dev of 04:26 UTC in it) and swap Shared, Server and Client into your local copy. The six arms of tier 7 to 12 from 8a and 8b stay in it.

## Part 1: package 9a (12 models: Junk, Salvage, Street, Riot, Military, Siege `Fist`, each with a `Left`)
These have no `Full` model and no effect. One model is for close up and for far away.
1. Move the old models of the same names to `BeforeGuns`, install the plugin, set `BuildKitModels = true`. Expect 12 names, no KEPT, no FAILED.
2. One daylight picture of each arm, filling most of the picture, `studio/<ID>.jpg`, and `studio/<ID>Left.jpg`. Push.
3. Play by day, right and left arm on a mech, a standing mech in front. For each arm: do both sides hit, is the left the mirror image, do the pieces stay together at rest, bent (elbow at its most) and stretched? `play/<ID>.jpg`, `-bent.jpg`, `-stretched.jpg`.
4. Look hard at the elbow of StreetFist and MilitaryFist when it is bent: do the plates of the upper arm and the forearm go through each other so that a player would notice?
5. One line for each arm in `result-9a.md`. Push.

## Part 2: speed (only when this thread says GO, the PC is ours alone from 9:15 to 9:30 PM San Diego time)
Scripts are in `tmp-guns/fps/`. They only go into the local copy, take them out after it.
1. `ArmsFps.server.luau` into ServerScriptService, `ArmsFps.client.luau` as a LocalScript into StarterPlayerScripts, the Workspace attribute `MechTest = 0`. Set `ArmsFpsCenter` (Vector3) to a flat, open spot in the arena where 8 x 4 mechs fit 160 studs apart. All twelve arms have their models (8a, 8b, 9a).
2. Play once. It runs by itself for about 4 minutes: 32 walking mechs without arms, with two machine guns instead, with two punching arms, and all three again. Leave mouse and window alone. The output has lines that start with ARMSFPS.
3. Before it starts, write down the free memory and what else runs. If a run looks disturbed, play it again.
4. One picture of the "arms" run, `fps/arms.jpg`: are there 32 mechs, and do the arms punch?
5. `result-fps.md`: all ARMSFPS lines, the memory, the size of the window. Push right away.
6. If "arms" is more than 3 FPS under "guns": MicroProfiler or os.clock() totals for `Arms`, `ArmSkin`, `ShowpiecePlayer` and `Walk`, one more run with `ShowpiecePlayer.start` switched off, and push that too.
