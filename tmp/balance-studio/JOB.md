# Studio job: the new balance and the melee mechs

Rules: work only in local copies. Never open, change, save or publish the shared place. Upload nothing. Change no code of the game and no
branch that is checked out. **Before you open a window: drive C needs at least 20 GB free and at most four other Studio windows may be
open. Otherwise wait and say so.** One window at a time, and close only the window you opened.

1. New temporary folder. In the repo's clone `git fetch origin tmp/balance-studio dev`, then `git archive origin/tmp/balance-studio | tar -x -C <folder>/new` and
   `git archive origin/dev | tar -x -C <folder>/old`. Write down both commits.
2. `~/.rokit/bin/rojo.exe build -o ../new.rbxl` in `new`, and `-o ../old.rbxl` in `old`.
3. Map: a copy of the newest saved local map you find that has `Workspace.SoloYard` with `SpawnPoints`, for example
   `C:\Users\justi\AppData\Local\Temp\claude\s\362261830067\scratchpad\dock-test3.rbxl` or one a later test left behind. Copy it, never edit it. Say which one.
4. In `<folder>/new`, three times:
   `lune run tmp/balance-studio/place.luau ../map.rbxl ../new.rbxl ../lanes.rbxl lanes`,
   the same with `../arena-new.rbxl arena`, and with `../old.rbxl ../arena-old.rbxl arena`.
5. Open `lanes.rbxl` with the Studio MCP's `open_place`. Play with one player. It tests every gun against a starter mech, a full mech, a huge
   one and a lopsided one, and then 18 duels of melee mechs, all on a floor 4,000 studs up. Read the output until `BALANCE RESULT done`, up to
   10 minutes. Keep every line that starts with BALANCE and every red error, also of the game's own scripts.
6. Meanwhile take pictures. On the client, set the camera to Scriptable and look from the side:
   - `ten guns at full mechs`: the lanes of the machine gun (x = 0), the launcher (x = 3200) and the mortar (x = 4000), from about (x + 400, 4150, 0) toward (x, 4060, 0).
   - the duels: `Buzzsaw against starter` (middle x = 0, z = 4000) and `Gorilla against starter` (middle x = 15600, z = 4000) once they touch. Do the
     blades reach the other mech or pass under it? Does the look and sound of 14 cuts a second get to be too much?
7. Stop. Open `arena-new.rbxl`, Play for a bit over 5 minutes until `BALANCE RESULT done`. Ten bots fight in the arena. Close it and do the
   same with `arena-old.rbxl`. Keep all lines of both.
8. End: `save_place` (the local file), then `close_place`, only your window. Delete your temporary folder except the output.
9. Lines as `lanes.txt`, `arena-new.txt`, `arena-old.txt` and pictures as `.jpg` into `tmp/balance-studio/result` on a new branch
   `tmp/balance-studio-result`, from a separate clone or worktree. Push it. No pull request. Answer with the numbers, the errors and what you saw.

If something of the test itself breaks, fix the test in your folder, say what you changed, and go on. Don't fix the game.
