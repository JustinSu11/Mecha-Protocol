# Third try of the new arena in a local test copy: ground, wrecks, lifts and driving

About 45 minutes: part A in Edit, part B in Play. Nothing here touches the shared place. Justin approved building this arena in a test copy on 2026-12-24 at 07:20 UTC ("Build this arena").

**Rules.** Never open, save or publish the shared place. Work in one Studio window that you open yourself, and leave every other Studio window alone. Never record the screen. Take pictures only with the Studio connector's `screen_capture` of your own window. Upload nothing. Don't measure FPS. If Studio or the PC gets so slow that it bothers the other windows, stop and report. If something is refused, don't look for a way around it: report it. If a script here fails, fix that line in your copy, say what you changed, and go on.

1. Fetch the branch `tmp/new-arena` into your own worktree or a new temp folder. The files are in `tmp-arena/`.
2. Copy the same map as before: `C:\Users\justi\AppData\Local\Temp\claude\s\290514678917\scratchpad\bay\map.rbxl` (23 December 2026). Never edit the original.
3. Unpack the game code of the branch `feat/new-arena` into a new folder (`git fetch origin feat/new-arena`, then `git archive origin/feat/new-arena | tar -x -C <folder>`), and build it there: `rojo build -o <code.rbxl>`. In `tmp-arena/`: `lune run bake.luau <copy.rbxl> <code.rbxl> <new-arena-test-3.rbxl>` (rojo and lune are in `~/.rokit/bin`).

## Part A: Edit
4. Open a new Studio window and open that file in it with the connector's `open_place`. Check with `list_roblox_studios` that you talk to that window before every step.
5. In Edit, with `execute_luau`, one after the other. Keep everything they print, and wrap long ones in `task.spawn` if the connector has a time limit:
   - `local ground = require(game.ServerStorage.NewArena.Ground) ground.keep(workspace.SoloYard) ground.write(workspace.SoloYard) ground.marks(workspace.SoloYard)`
   - `local look = require(game.ServerStorage.NewArena.Look) look.clear(workspace.SoloYard) look.light() look.measure(workspace.SoloYard) look.lifts(workspace.SoloYard) look.hideLifts(workspace.SoloYard, true)`. Tell me above all how many of the 32 pads take a lift of 360 studs.
   - `local wrecks = require(game.ServerStorage.NewArena.Make)() print(wrecks.kit(), wrecks.landmarks(workspace.SoloYard))`
   - `local look = require(game.ServerStorage.NewArena.Look) look.roll(workspace.SoloYard) look.count(workspace.SoloYard)`
6. Highest graphics quality. For each of `"over"`, `"giant"`, `"low"`, `"gully"`, `"air"`, `"ring"`, `"pit"`, `"flats"`, `"road"`, and the numbers `1` to `10`: run `require(game.ServerStorage.NewArena.Look).at(<name or number>)`, wait three seconds, take a `screen_capture`, and save it as `<name>.jpg` or `site-<number>.jpg`, 1600 wide.
7. Do the wrecks take their paint? They should be bone, ochre yellow, dark red, teal, sage green and slate gray with rust between. If all are gray or white, the tint doesn't work: say so, and look at `AlphaMode` and `Color` of the SurfaceAppearance on one mesh.
8. Look at the pictures yourself. Say plainly what is wrong: wrecks that float or sink into the ground, black or see-through faces, letters the wrong way round, no shadows from the wrecks, flicker, steps or ripples in the ground, washed out or dark colors, wheel tracks with hard edges.
9. **Measure the light.** The average brightness (0 to 255) of the whole picture and of the lower half, for `over`, `low`, `ring` and `site-1`.
10. Change three things one at a time and take `over` and `site-2` again after each, then set it back: a) graphics level 1 (`-level1`), b) graphics level 3 (`-level3`), c) level 21 with `Lighting.EnvironmentSpecularScale = 0.8` (`-shiny`).
11. Push the pictures in `tmp-arena/shots-3/` to a branch your git rules allow. Push after step 6 too, so I can start looking. Then go on with part B without waiting for me.

## Part B: Play, no speed measuring

12. In Edit: `local look = require(game.ServerStorage.NewArena.Look) look.hideLifts(workspace.SoloYard, false) look.bigLifts(workspace.SoloYard) workspace:SetAttribute("ArenaTrial", true)`. Then `save_place`, so nothing is lost if Play crashes.
13. Start Play. The test runs by itself and prints lines that start with `ARENATEST`, up to `ARENATEST RESULT done` (about 8 minutes). It lifts 32 mechs into the arena, drives small and huge ones to every lift, and then stands three mechs inside their walls. Keep all of these lines, and every red error. If it stops with an error, say so, and go on with the next step that still works.
14. Pictures in Play, after RESULT. On the server: `workspace:SetAttribute("ArenaView", "small-out")`, wait 6 seconds, take a `screen_capture`. Do this for `small-out`, `small-in`, `small-top`, `giant-out`, `giant-in`, `giant-top`, `lopsided-out`, and the numbers 2, 5 and 8. Then `workspace:SetAttribute("ArenaStageOut", 0.5)` and `small-out` again, as `small-half.jpg`. Look at each one: do the walls close at the corners, does the mech fit inside, does anything float, flicker or stick out of the ground?
15. A real match: on the server `workspace:SetAttribute("ArenaView", nil) workspace:SetAttribute("ArenaMatch", true)`, and wait for `ARENATEST ready for a real match`. Then the player's own way: press E at the rig, walk into the airlock, and wait up to 90 seconds for the bots and the start. Take a `screen_capture` of the player's own view: in the airlock, on the lift while the walls stand (they sink 3 seconds after the lift is up), right after they sank, and after 30 seconds of driving. Are the walls around the own mech see-through for its pilot, and does the camera stay outside the walls and the ground? Let the match run for two minutes and keep the `ARENATEST match:` lines, which say how many bots get nowhere.
16. Stop Play, `save_place`, `close_place`. Close only your own window. Keep the file and say where it is. Push the pictures.

Report: all printed lines, the seconds, the measured numbers, and what you saw.
