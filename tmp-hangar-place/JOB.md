# Put the new hangar and its yard into the shared place (about 25 minutes, without the Play test)

It replaces the old hangar ring with the 32 new bays, the yard in the middle, the modeled pieces of both and the big screens. Justin
approved the looks on 2026-12-24 (bays 08:21 UTC, yard 11:22 UTC) and saving them in the shared place, with a backup first. **Never publish,
never restore a version, no uploads.** Only the thread that has the shared place runs this.

**Before it:** the new arena is in the place, 16,200 studs from the middle of the hangar, `SoloYard.Arena` has the attribute `Middle`, and
nothing of the old arena stands inside the ring any more. The arena's step (`tmp/arena-place`) does that, and has to have ended with
`ARENA OK, done`: its undo refuses once this step is in. The build checks the first two and stops if they aren't so. The code of PRs 1183,
1191 and 1324 has to be in the place before anyone plays, because the old code looks for airlocks. The build itself doesn't need it.

1. `git archive origin/tmp/hangar-place tmp-hangar-place | tar -x -C <folder>`. Put `HangarPlace.rbxmx` into the Plugins folder. It only waits
   for its signal, in the shared place or in a copy that has the Workspace attribute `MechaHangarCopy`.
2. Open the shared place. Output shows `HANGAR plugin is there and waits`. Save once: that is the backup. Write down its version number and the
   children of `ServerStorage` with their number of descendants.
3. Edit mode: `workspace:SetAttribute("MechaHangar", "build")`. It loads every mesh, checks the place, keeps a copy of the old hangar in
   `ServerStorage.HangarBefore`, builds, and compares what stands there with the numbers below. That took 41 to 56 seconds in three local
   copies of the place on 2026-12-25, and build, undo, check and done all passed there. Wait for one of these lines:
   - `HANGAR OK, build`: go on.
   - `HANGAR WRONG` with `nothing was changed`: report the lines and stop.
   - Any other `HANGAR WRONG`: report the lines. If the thread that has the place doesn't say otherwise, set `MechaHangar` to `undo`, wait for
     `HANGAR OK, undo` and stop. Ground that was cleared inside the ring doesn't come back with it. It is in the backup.
   Lines `stands in the way of mechs` and `old ground shows` mean that something of the old arena is still there. Take that away and set
   `MechaHangar` to `check`. The rest doesn't have to be built again.
4. Look at it once in Edit: one bay, the yard from above, one gate with its number. Pictures only of the Studio view.
5. `workspace:SetAttribute("MechaHangar", "done")` deletes the copy of the old hangar and what was taken out of it, once the check passes
   again. `ServerStorage` then has the same children as in step 2.
6. Save. Write down the version number. Take the plugin out of the Plugins folder.
7. Play, with the code in the place: spawn, walk to the dock, build desk, ride the lift, plug in, drive out through the gate, shoot a
   target in the yard, look at the four big screens, press FIGHT. No red error names our scripts.

## Expected numbers

The same scripts, run on a stand-in of the place, give these. The plugin compares them itself.

| What | Number |
| --- | --- |
| Shells and Looks | 32 each, with 1,344 and 1,632 parts |
| Yard, YardLook, YardTargets, OuterGround | 543, 847, 8, 40 |
| Meshes of the docks | 3,200 |
| Tags Overhead, BehindMech, ServiceArm, StageScreen, StageStrip | 1,136, 288, 64, 4, 4 |

## Pack it again

After a change to `models/map` or `models/assets.json`: `lune run tmp-hangar-place/make.luau tmp-hangar-place/HangarPlace.rbxmx`, and
`lune run tmp-hangar-place/try.luau <plugin>` runs build, check, undo and done outside of Studio.
