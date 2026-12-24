# Fifth try of the new arena: smoother ground, all wrecks and the giant at the new size

About 20 minutes, all in Edit. Justin gets to see these pictures, so they have to look good.

**Rules.** The same as in JOB3.md: never the shared place, never publish, no screen recording, no uploads, no frame measuring, no Play in this part. One Studio window of your own. If a script fails, fix that line in your copy, say what you changed, and go on.

1. Close your window `new-arena-test-4` without saving. Keep the file.
2. Fetch `tmp/new-arena`. Bake a new file with the same map and the same code as before: `lune run bake.luau <copy.rbxl> <code.rbxl> <new-arena-test-5.rbxl>`. Open it in a new window. Highest graphics quality.
3. In Edit, with `execute_luau`, one after the other. Keep everything they print:
   - `local look = require(game.ServerStorage.NewArena.Look) look.clear(workspace.SoloYard) look.hangarAway(workspace.SoloYard) look.light()`
   - `require(game.ServerStorage.NewArena.Ground).write(workspace.SoloYard)` in a `task.spawn` (12,500 squares, about 4 minutes).
   - `require(game.ServerStorage.NewArena.Ground).marks(workspace.SoloYard)`
   - `local look = require(game.ServerStorage.NewArena.Look) look.measure(workspace.SoloYard) look.hideLifts(workspace.SoloYard, true)`
4. **Before the wrecks:** `local look = require(game.ServerStorage.NewArena.Look) look.blocks(workspace.SoloYard)`, then pictures of `rock`, `mechs` and `road` with `look.at(name)`, 1600 wide, three seconds after each change. Push them right away to `tmp-arena/shots-5/` and tell me in one line. Don't wait for me. Then delete the two parts named `SizeBlock` in `SoloYard.Arena`.
5. The wrecks: `local wrecks = require(game.ServerStorage.NewArena.Make)() print(wrecks.kit(), wrecks.landmarks(workspace.SoloYard))`, then `local look = require(game.ServerStorage.NewArena.Look) look.roll(workspace.SoloYard) look.count(workspace.SoloYard)`. Write down the seconds, the meshes and the memory (`Stats:GetTotalMemoryUsageMb()`).
6. Pictures of `"over"`, `"low"`, `"giant"`, `"gully"`, `"road"`, `"flats"`, `"ring"`, `"pit"`, `"air"`, and the numbers `1` to `10` as `site-<number>.jpg`. If the camera stands inside a rock or a wreck, or a hill hides the subject, move it a little and say how.
7. Look at each picture yourself and say plainly what is wrong: needles, holes, torn or stepped edges of roads, pale spots on roads, wrecks that float or sink, faces that are missing or black, gaps where a wreck is cut into several meshes, one texture that repeats visibly, haze that hides too much, colors that are washed out or dark.
8. The average brightness (0 to 255) of the whole picture and of the lower half, for `over`, `low`, `ring` and `site-1`.
9. Save the file, write down its size in bytes, push all pictures to `tmp-arena/shots-5/`, keep the window open and wait: the driving test comes next.
