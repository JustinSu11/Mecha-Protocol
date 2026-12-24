# Does the new yard work? Second round

About 40 minutes. The same test as in the first round, with its mistakes fixed and more of the game in it: the countdown on the way up is right now, all mechs drive 2.5 times faster (as in the new arena), and the hangar has its new, brighter light.

**Rules.** Work only in local copies. Never open, change, save or publish the shared place. Upload nothing. Drive C needs at least 20 GB free, and at most four other Studio windows may be open. One window, and close only that one at the end. **No Play before 12:45 UTC**, because something gets filmed on the PC. No frame rate is measured here, so it can run beside other tests.

1. New temporary folder. `git fetch origin tmp/yard-test`, `git archive origin/tmp/yard-test | tar -x -C <folder>/repo`.
2. In `<folder>/repo`: `~/.rokit/bin/rojo.exe build -o ../code.rbxl`, then
   `lune run tmp/yard-test/place.luau ../map.rbxl ../code.rbxl ../yard.rbxl`. `map.rbxl` is the same copy of the map as in the first round.
3. Open `yard.rbxl`. In the Edit session: `return require(game.ReplicatedStorage.YardTrial.setup)()`. Keep the answer. If it stops with an error, send me the error right away. No pictures in Edit this time.
4. Save the file under the same local name, start Play, and wait for `YARDTEST RESULT done` (about 10 minutes). Keep every YARDTEST line and every red error or warning that isn't from Roblox itself, with its time. If a test stops, let the rest run. The test brings its own bots, so nothing has to be changed in it.
5. Still in Play, set attributes on Workspace **on the server's side**:
   - `YardMech = "giant"`, wait for "the mech is out in the yard", then `YardCrowd = true`. Then `YardView` = 1 to 8, a picture of each, after 6 seconds, 1600 wide. Then `YardView = 0` and a picture of what the pilot sees.
   - Two pictures from the pilot's side in the yard: looking toward the sun, and with the sun behind. In the first round everything toward the sun was washed out in yellow.
   - `SlowRise = 30`, then `YardStart = true`, this time still with the giant. A picture every 3 seconds until the lift is up: the shaft and the way up. I want to see how much of the giant mech and of the arena its pilot sees.
   - When it is up: one picture, then `YardEnd = true`, and one of the mech back in its dock.
6. Push the pictures as `.jpg` and all lines as `output.txt` to `tmp/yard-test/result-2` on the branch `tmp/yard-test-result`. Close your window. Answer with the FAIL lines first, then what looked wrong in the pictures. No pull request.
