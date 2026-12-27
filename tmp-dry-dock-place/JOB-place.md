# Turn a copy of the version's file into Dry Dock's own place (about 25 minutes)

Justin accepted Dry Dock's look on 2026-12-27 at 18:30 UTC ("Accept it as it is"). This builds it in the spot of the first arena, in a **local copy**
of `everything-q-map.rbxl`. It never runs in the shared place (125952188173765), uploads nothing and publishes nothing.

The file holds an older version of the code. Leave it as it is: the version thread puts the newest in afterwards.

**Needs** the IDs of [JOB-upload.md](JOB-upload.md) in `models/assets.json`. Then pack it: `lune run tmp-dry-dock/make.luau <MechaDryDock.rbxmx>` and
test it: `lune run tmp-dry-dock/try.luau <MechaDryDock.rbxmx>`.

1. Copy `D:\projects\mp-test-place\everything-q\everything-q-map.rbxl` (41.4 MB) to `dry-dock.rbxl`. Put the packed `MechaDryDock.rbxmx` into the Plugins folder, and take out every other plugin of
   ours that waits for a signal.
2. Open `dry-dock.rbxl` with at least 17 GB of memory free. Output shows `DRYDOCK plugin is there and waits`.
3. In Edit: `workspace:SetAttribute("MechaArenaCopy", true)`, then `workspace:SetAttribute("MechaDryDock", "build")`. It loads every mesh and picture
   first. `DRYDOCK WRONG` with `nothing was changed`: report the lines and stop. Any other `WRONG`: close without saving and report.
4. `DRYDOCK OK, build`: take the attribute `MechaArenaCopy` away and save to the same local file. Write down its size: Roblox takes places up to 100 MB, and the code still has to fit in.
   **Nothing after this step may be saved into that file.**
5. **Look at the ground.** Its real pictures were never seen in Roblox before: in the trial, thin sheets stood in for them. Quality level 21, no panels, no grid. For each of
   first set `MechaArenaCopy` to true again, then `lift24`, `place`, `hero`, `air`, `lift0`, `lift4`, `lift8`, `lift12`, `lift16`, `lift20`, `lift28`: `workspace:SetAttribute("MechaDryDock", "view <name>")`, wait for
   `DRYDOCK OK`, then a picture of the view alone, 1600 x 900, as `dry_dock-<name>.jpg`. There are no mechs in them, and the lids of the lifts lie on their places. Then
   `hero` again at 1920 x 1080 as PNG, without signs, for the loading picture. Push all of them to `tmp/dry-dock-place-look`, and don't judge the colors.
   Studio may have to stay open for a second round: the colors of the ground can be tried with `workspace.Terrain:SetMaterialColor`.
6. Later, when the version thread has put the code in: play once with bots: lifts, the first fight, a new roll of the places, back to the hangar. No red error names our scripts. Write down the frames
   per second beside those of the first arena: this map has about 230 more detailed boulders.
