# See Dry Dock's new sand and rock in Studio, from memory (12-27)

About 40 minutes, in one window of your own, with a local file. Everything comes from memory: **no upload, nothing saved, nothing published, never the
shared place (125952188173765), no recording, no click from Justin.** Don't take their mouse or keys and don't touch other windows. Leave out everything
that isn't written here.

**Before you open Studio:** mouse and keys quiet for 3 minutes, at least 20 GB free on C, at least 17 GB of memory free, at most one other Studio window, and
nobody measures a frame rate or records. If one of them isn't so, open nothing, look again every 3 minutes for up to 30 minutes, and report the numbers if it
stays so.

1. A fresh folder. Copy the first arena's test file into it as `new-look-11.rbxl` and never change the original:
   `C:\Users\justi\AppData\Local\Temp\claude\s\958771062813\scratchpad\arena12\new-arena-test-12.rbxl`. If that one is gone, the newest kept test place of the first
   arena (`new-arena-look-*.rbxl`, or the copy that `map-look-9.rbxl` or round 10 came from). Never press Play in it.
2. `git fetch origin tmp/new-look-pack`, then `git archive` its folder `new-look-pack`. If older `MapLook_*`, `MapPaint_*` or `MapNew_*` plugins are in the Plugins folder,
   move them out into your folder and put them back at the end. Put these three in: `MapLook_shared.rbxmx`, `MapLook_dry_dock.rbxmx`, `MapNew_dry_dock.rbxmx`.
3. Open the copy, highest quality (`settings().Rendering.EditQualityLevel = Enum.QualityLevel.Level21`), "Show Hover Over" off, `workspace:SetAttribute("ArenaTrial", true)`.
   Output shows `MAPLOOK shared`, `MAPLOOK dry_dock` and `NEWLOOK is there and waits`.
4. `workspace:SetAttribute("MapLook", "shared build")`, wait for `MAPLOOK OK shared build` (1 to 5 minutes). Then `workspace:SetAttribute("MapLook", "dry_dock build")`, wait for
   `MAPLOOK OK` or `WRONG` (up to 12 minutes).
5. `workspace:SetAttribute("MapNew", "on")`, wait for `NEWLOOK OK on: ...` (1 to 3 minutes). It has to name more than 26 pieces of rock.
6. One view, always in this order: `workspace:SetAttribute("MapLook", "dry_dock view <name>")`, wait for `MAPLOOK OK`; then
   `workspace:SetAttribute("MapNew", "ground")` without moving the camera, wait for `NEWLOOK OK ground` (10 to 90 seconds), 3 seconds more, then a picture of the view alone,
   1600 x 900, `shots11/dry_dock-<name>.jpg`. No panels, selection or grid. Never move the camera to make a picture prettier. The sheets fit only the view they were made for.
   Start with `lift24`, `lift16`, `hero` and **push these three at once**. Then `lift28`, `lift20`, `lift12`, `lift8`, `lift4`, `lift0`, `place`, `air`, and push.
7. Look at each picture: anything white, black, floating, a checkerboard, a missing rock, holes in the ground, a hard line between two materials. Report it with the picture and the spot.
8. **Keep the window open** after the last push and report. An answer comes as the file `new-look-pack/AGAIN.md` on `tmp/new-look-pack` (values to try, and which views to
   take again). Fetch every minute, for up to 40 minutes. If it doesn't come, go on with step 9.
9. Close the window without saving, take the three plugins out, put back what you moved and both settings.
10. Clean up: delete what this job made on the PC, once everything is pushed: the copy, the three plugins, the unpacked branch. Leave files of earlier jobs and other
    threads alone. Report the free space on C and D, and the time.

Push to the branch `tmp/new-look-shots`, or to the branch that you may push to, and say its name. Keep every `MAPLOOK` and `NEWLOOK` line in `shots11/log.txt`.
**If a `WRONG` comes from NewLook.luau:** the script is `MechaMapNew.Main`. Fix that line in your copy of the plugin, say what you changed, and go on. If it needs more than two tries, push the
lines and report.
