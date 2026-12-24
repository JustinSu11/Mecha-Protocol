# Second half of the eighth step: the pictures for Justin

About 50 minutes. It goes on where JOB8.md stopped at 13:15 UTC, with the same rules: never the shared place, never publish, no screen recording, no uploads, no FPS, no question to Justin and nothing that needs a click from Justin. If a script fails, fix that line in your copy, say what you changed, and go on.

**Before you open the window:** at least 20 GB free on C, at least 17 GB of free memory, and at most two Studio windows beside yours. If one of them isn't so, open nothing and report the numbers.

1. Fetch `tmp/new-arena` and `tmp/new-arena-code` again, both have changed. Build the code (`rojo build -o <code.rbxl>`), then in `tmp-arena/`: `lune run next.luau <new-arena-test-8.rbxl> <code.rbxl> <new-arena-test-8b.rbxl>`. The ground is already saved in `new-arena-test-8.rbxl`, so don't write it again.
2. Open `new-arena-test-8b.rbxl`, highest graphics quality. Do step 4 of JOB8.md: make the wrecks, then the pictures `over`, `air`, `road`, `low`, `giant`, `flats`, `edge`. Look at them: is the rust brown and calm, are far wrecks and the crowd free of white dots, do letters stand side by side?
3. Press Play and **do the pictures first**: step 6 of JOB8.md, all 18 scenes with a pilot and a mech. Look at each one before you push it. Push them and report as soon as they are there, without waiting for an answer.
4. Step 7 of JOB8.md: the walls around the lifts, `"walls:1"`, `"walls:3"`, `"walls:5"`, `"in:1"`, `"in:5"`, and what it prints while they sink.
5. The low graphics levels at the end of step 6: `Level01`, `Level03` and `Level07`, views `over`, `low`, `edge`, `scene:tanks`. Then back to the highest.
6. Set `ArenaStop` to nil and let the test run on: the drives and the fight, up to `RESULT`. New lines say what a bot that stands still is made of, how much of it is left, and whether it repairs. Keep all `ARENATEST` lines and every red error. Stop waiting after 12 minutes.
7. Step 8 of JOB8.md (`ArenaWalk`).
8. Stop Play. **As the very last thing**, in Edit: `print(require(game.ServerStorage.NewArena.FarTest)(workspace.SoloYard))`. It takes the real arena and the ground away and shows the simple backdrop that weak phones will see far away. Then set the camera with `look.at` to `over`, `air`, `low`, `edge` (it may complain that wrecks are missing, then set `CameraType`, `FieldOfView` and `CFrame` from `look.view(workspace.SoloYard, name)` yourself), pictures `far-over.jpg` and so on. They should look like the pictures of step 2 with fewer details: say where the colors or the outline differ. **Never save the file after this step.**
9. Push everything (the lines as `shots-8/log-b.txt`), close the window without saving, and report: the four pictures you would show Justin first, what is wrong, and that the window is closed.
