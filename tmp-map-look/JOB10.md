# Ninth round of pictures: all seven maps in one window (12-27)

Everything about safety, the window, the memory and the clean-up is as in [JOB9.md](JOB9.md), steps 1 to 4, 6, 9 and 10. Read them again first: at most
two Studio windows on the PC in all, one of them ours, only after 3 quiet minutes of mouse and keys, nothing saved, nothing published, never the shared
place, only our own temporary files deleted. **Start only when `tmp-map-look/READY10` is on `tmp/map-look`.** The files are named after round 10.

- **New since round eight:** all seven `MapLook_<map>.rbxmx` are packed again. `MapLook_shared.rbxmx` is the same. No haze pictures. `MapTrial.rbxmx` isn't needed.
- **`MapLook_sheet.rbxmx` is new** and goes into the Plugins folder with the others (Output: `SHEET is there and waits`).
- **Order:** `dry_dock`, `watch_hill`, `caldera`, `glacier`, `fairground`, `slag_works`, `crevasse`.
- **Pictures of each map,** 1600 x 900, `shots10/<map>-<name>.jpg`: `air`, `hero`, `place`, `lift4`, `lift8`, `lift12`, `lift16`, `lift20`, `lift24`, `lift28`,
  `lift0`. Slag Works also `lift5`, `lift21`, `lift23`, and The Crevasse `lift17`, `lift22`, `lift27`.
- **One more picture of each map from outside of the stands:** after `air`, move the camera 3,000 studs further back and 1,500 studs lower, look at the same
  point, picture `shots10/<map>-behind.jpg`. It shows the rocks behind the stadium. They must stand on the plain and not float.
- **The hand-painted sample, on `dry_dock` only,** 4 minutes, right after its other pictures. Justin asked for it, so push these eight pictures at once, before
  anything else. For the views `lift4` and `place`: set the view, wait for `MAPLOOK OK`, 1 second, and don't move the camera any more. Then four pictures of
  exactly the same view, `shots10/paint-<view>-<look>.jpg`: `now` without a sheet, then `workspace:SetAttribute("MapSheet", "all")`, wait for `SHEET OK`
  (up to 40 seconds), 3 seconds more, picture `real`; the same with `"over"` for `over` and with `"paint"` for `paint`. Then `"off"`.
  If it says `SHEET WRONG`, note the line and go on without the sample. Nothing gets uploaded for it.
- Check every name against its picture before you push. Push after each map, while the next one builds.
- Look for: anything white, black or floating, a checkerboard, a missing mesh, a mech in the ground, dark spots in rows. Report it with the picture and the spot.
- At the end the file `tmp-map-look/CLOSED10`, one line as in step 9.
