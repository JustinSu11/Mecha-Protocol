# Fourth try of the new arena: 2.5 times wider (16,000 studs across)

Justin chose "2.5 times wider" on 2026-12-24 at 09:16 UTC. This part only asks one thing: does Roblox carry a ground this large? About 15 minutes, all in Edit.

**Rules.** The same as in JOB3.md: never the shared place, never publish, no screen recording, no uploads, no frame measuring, no Play in this part. One Studio window of your own. If a script fails, fix that line in your copy, say what you changed, and go on.

1. Close your window `new-arena-test-3` without saving. Keep the file.
2. Fetch `tmp/new-arena`. Bake a new file with the same map and the same code as before: `lune run bake.luau <copy.rbxl> <code.rbxl> <new-arena-test-4.rbxl>`. Write down the size of that file in bytes. Open it in a new window.
3. In Edit, with `execute_luau`, and keep everything they print:
   - `local look = require(game.ServerStorage.NewArena.Look) look.clear(workspace.SoloYard) look.hangarAway(workspace.SoloYard) look.light()`
   - `require(game.ServerStorage.NewArena.Ground).write(workspace.SoloYard, 200)` (200 squares, to know the speed)
   - `require(game.ServerStorage.NewArena.Ground).write(workspace.SoloYard)` in a `task.spawn` (12,400 squares, a few minutes). If it would take over 10 minutes, or Studio's memory goes over 8 GB, stop it and report.
   - `local g = require(game.ServerStorage.NewArena.Ground) g.marks(workspace.SoloYard) local look = require(game.ServerStorage.NewArena.Look) look.measure(workspace.SoloYard) look.hideLifts(workspace.SoloYard, true) look.blocks(workspace.SoloYard)`
4. Save the file and report **first of all**: its size in bytes, `workspace.Terrain:CountCells()`, `Stats` memory (total and `GraphicsTerrain`), and the seconds that `write` took. Another thread waits for this answer.
5. Highest graphics quality. Pictures with `Look.at(name)` as before for `rock`, `mechs`, `over`, `low`, `road`, `flats`, `ring`, `pit`, `air`, 1600 wide, three seconds after each change. The red block is a normal mech (100 studs), the blue one the biggest (330).
6. Look at the rock closely: is it blocky with ledges, or does it look melted or stringy? Are there needles, holes, floating bits, or sand on steep walls? Do the edges of the roads look torn or stepped?
7. Push the pictures to a branch your git rules allow, in `tmp-arena/shots-4/`. Keep the window open and wait: the wrecks in the new size come next.
