# Dock 01 in the shared place

One job for Studio on Justin's PC, in the shared place 125952188173765. Work from this branch (`tmp/hangar-solid-upload`) in a worktree of its own. It is never merged. Read `docs/maps/dock-design.md` and request D195 in `docs/HANDOFF.md` first.

## Other jobs run at the same time

Since 2026-12-22 22:45 UTC two other upload jobs (mech looks, and ten parts) and a match check run on this PC too, each in its own Studio window.

- Open your own Studio window, git worktree and local test copy. Never touch, close or save another window, Justin's included. Check which window is active in the Studio connector before every call.
- Studio loads every local plugin in every window. Before you open one, list the local plugins and make sure that no other job's upload plugin would start in it. If one would, wait and report. Don't remove another job's plugin. This job needs no plugin.
- **Edits in the shared place are live for every window and go along with anyone's save. So don't edit it before you are told that the save is yours.** Steps 1 and 2 and the upload of the three pictures change nothing there and can run now.
- FPS is measured only when you are told it is your turn, because other windows slow the numbers.

**Stop and report after step 3a.** Go on with step 3b only when this session is told that it is its turn to save.

## Limits

- Never publish, and never restore an old version: that would undo other threads' work. To go back, undo only your own changes, from the copies in step 3.
- Touch only `SoloYard.HangarRing.Docks.Dock01`, the wall of `Concourse.Bay01`, the four `Hangar...` materials, and what `dock.luau` moves to `ServerStorage.HangarLeftovers`. The other 31 docks stay as they are.
- Never edit synced scripts, and don't fire the part build trigger.
- Upload only the three pictures here. The 66 meshes and the other nine pictures are uploaded already.
- If someone else is in the place, don't edit. Check before step 3 and again before saving.
- If a prompt appears or a step is refused, stop, leave the place as it was, and report the exact step and wording.

## 1. Read the live state (5 min)

The map has changed since version 154, when this dock was last tried. Report:

- the version, and who is in the place
- `DockPlan.BRIDGE` is 64, and the server's `DockAccess` has `MaxActivationDistance = 26`. If not, stop: the scripts aren't synced
- Dock01 is still the old dock of `docs/maps/dock01-before.jpg`, with no attribute `NewDock`
- the name of the dark lower wall panel in Bay01 (we think `Dado`), and that `Containment` uses `HangarWall`
- which of `RiotFrame`, `SiegeRailgun`, `MilitaryScattergun` and `RiotLauncher` are in `ReplicatedStorage.PartModels`. They lie on the racks. Some were remade since, so check later that they fit their shelves

## 2. Try the dock (15 min)

Use a local copy: `/mnt/project-files` isn't on this PC, so look for a saved `.rbxl` that has `SoloYard.HangarRing` with the modeled docks, and swap in the scripts of `origin/dev` built with `rojo build`. Open it with the connector's `open_place`. In a local copy you can also set the materials in Edit, so do step 3a first there and look at the dock with its real pictures, by day and by night. If there is no such copy, use an unsaved playtest of the shared place in your own window. The new pictures can't show in that one.

Build it on the playtest's server with the D195 snippet, without `materials.apply` if it is a playtest. Look at what changed since the last try, and take a shot of each:

- the two halves of the closed bridge meet, with no gap, and the open bridge clears the airlock and the mech
- the tool chest and cable drum stand clear of the signpost, the floor number, the stairs and the column
- the lift's buttons show at the gate and inside the car, on all three stops. Ride all six ways
- the mech's top isn't washed out with the lights at 7

Then walk both stairs, plug in, drive out and back, and open the builder. Stop the playtest. If something is broken, fix `dock.luau` here and try again. Don't go on with a known fault.

## 3a. Upload the pictures (5 min)

1. Upload `deck_color.png`, `wall_color.png` and `steel_color.png`. What worked for the arena without a prompt: a small web server on 127.0.0.1 that serves only this folder, then the Studio connector's `upload_image`. Stop the server afterwards.
2. Put the three ids into `models/map/hangar_texture_ids.luau`.

Report now, and wait for your turn to save.

## 3b. Backup and materials in the shared place, in Edit (5 min)

3. Check who is in the place and that nobody else is editing. Save a version as the backup and write down its number.
4. For the way back: copy Dock01 and Bay01 into a new folder `ServerStorage.BeforeDock01`, and write down every property of `HangarWall` and `HangarSteel`.
5. Run `materials.apply` on the lower wall panel only. The new `HangarWall` also changes `Containment`. Look at the wall by day and in the floodlit night. It has to show gray plates in the wall's own color. If it is black, undo it and stop.

## 4. Build and save (20 min)

1. Run the full D195 snippet on Dock01 and its wall.
2. Take the six shots of the camera table in D195, with a mech in the dock, and compare each with `docs/maps/dock-mockup.jpg` and the before shots: walkways, bridge, stairs, lift, plates down to the floor, painted steel, the mech as the brightest thing in view. Fix what falls short in place, light or color, and look again.
3. Check Output for "Failed to upload TexturePack". If it is there, wait until the time it names and set one map again.
4. Check who is in the place, save, and write down the version.
5. Start a fresh playtest from the saved state, with nothing set by hand: the first pilot can plug in, and stairs, lift, bridge, driving out and back, builder and painting a part work. Measure FPS at Dock01 and at Dock02 when you are told it is your turn.
6. If something is broken that you can't fix, put Dock01, the wall and the materials back from `BeforeDock01`, save, and say so.

## 5. Hand over

Commit the picture ids and any fix to `models/map/` on `fix/hangar-solid-textures`, and the six after shots as one sheet, `docs/maps/dock01-after.jpg`, with the same cameras as the before sheet. Push that branch.

Report the versions (backup and new), what you ran and saw, the FPS, who was there, what you couldn't test, and what is left on the PC. Leave Studio open in Edit.
