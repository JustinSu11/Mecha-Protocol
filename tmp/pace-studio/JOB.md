# Studio job: do fights last as long as calculated, now that guns hit a third harder? (local copy only, about 15 minutes)

Code: branch `tmp/pace-studio`. It is draft PR 1288 at 813cd10f plus this folder.

Rules: own window, own local copy. Never open, change, save or publish the shared place, upload nothing, leave no plugin behind, change no code
of the game. Before you open a window: at least 20 GB free on C, at least 14 GB of memory free, and at most one other Studio window open. Studio
updated itself on 2026-12-24 at 23:19 UTC, so check the path in your start script. **Justin may publish from Studio at any moment.** Never touch a
window that isn't yours. If Justin starts using the PC or opens Studio, save your lines, close your window at once and tell me. If there is no
room, look again every few minutes for up to 30 minutes, then tell me. Run no lune tests there.

1. `git fetch origin tmp/pace-studio`, archive it into a new temporary folder `new`, there `rojo build -o ../code.rbxl`. Map: a copy of the newest
   saved local map that has `Workspace.SoloYard` with `SpawnPoints`. Copy it, never edit it. Write down the commit and the map.
2. In `new`, twice: `lune run tmp/pace-studio/place.luau ../map.rbxl ../code.rbxl ../lanes.rbxl lanes`, and the same with `../arena.rbxl arena`.
3. Open `lanes.rbxl`, Play with one player. Ten kinds of guns shoot at a starter mech each, then at a 400-part mech each. Wait for
   `BALANCE RESULT done`, about 4 minutes. While the full mechs get shot, take one picture on the client: camera Scriptable, from about
   (400, 4150, 0) toward (0, 4060, 0). Take it about 5 seconds after they appear, so the first holes show. Stop and close the window.
4. Open `arena.rbxl`, Play. 20 bots fight for 7 minutes, until `BALANCE RESULT done` and the `BALANCE fight length` line after it. Stop, close.
5. Keep every line that starts with BALANCE and every red error of the game's own scripts. Push them as `lanes.txt` and `arena.txt`, and the
   picture as `.jpg`, to `tmp/pace-studio/result` on your usual result branch, no pull request. No names of people, IDs or tokens.
6. Answer with the gun times for both mechs, the RESULT and fight length lines, and every red error. Delete your temporary folder.

If something of the test itself breaks, fix the test in your folder, say what you changed, and go on. Don't fix the game.
