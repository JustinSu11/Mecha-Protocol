# Turn a copy of the version's file into Dry Dock's own place (about 25 minutes)

Justin accepted Dry Dock's look on 2026-12-27 at 18:30 UTC ("Accept it as it is"). This builds it in the spot of the first arena, in a **local copy**
of `everything-q-map.rbxl`. It never runs in the shared place (125952188173765), uploads nothing and publishes nothing.

The version thread puts the code in afterwards, so the file must hold **none of our code**, only the map: check that `ServerScriptService`,
`StarterPlayerScripts` and `ReplicatedStorage.Shared` hold no scripts of ours before saving, and report it if they do. The builder doesn't add any.

**Needs** the IDs of [JOB-upload.md](JOB-upload.md) in `models/assets.json`. Then pack it: `lune run tmp-dry-dock/make.luau <MechaDryDock.rbxmx>` and
test it: `lune run tmp-dry-dock/try.luau <MechaDryDock.rbxmx>`.

1. Wait until the version thread says that `everything-q-map.rbxl` is complete. Copy it to `dry-dock.rbxl`. Put the packed `MechaDryDock.rbxmx` into the Plugins folder, and take out every other plugin of
   ours that waits for a signal.
2. Open `dry-dock.rbxl` with at least 17 GB of memory free. Output shows `DRYDOCK plugin is there and waits`.
3. In Edit: `workspace:SetAttribute("MechaArenaCopy", true)`, then `workspace:SetAttribute("MechaDryDock", "build")`. It loads every mesh and picture
   first. `DRYDOCK WRONG` with `nothing was changed`: report the lines and stop. Any other `WRONG`: close without saving and report.
4. `DRYDOCK OK, build`: take the attribute `MechaArenaCopy` away and save to the same local file. Write down its size: Roblox takes places up to 100 MB, and the code still has to fit in.
5. **Look at the ground first.** Its real pictures were never seen before: in the trial, thin sheets stood in for them. Take the eleven views of
   `tmp-map-look/PICTURES.md` and compare them with `arena-maps/to-8/shots15`. Sand, salt, roads and cliffs should have the same brightness. The
   color of each material stands in `tmp-dry-dock/land/Map.luau`, and the light grows with its square: a ground that is 20% too bright needs a
   color with 0.9 of the linear value.
6. Play once with bots: lifts, the first fight, a new roll of the places, back to the hangar. No red error names our scripts. Write down the frames
   per second beside those of the first arena: this map has about 230 more detailed boulders.
