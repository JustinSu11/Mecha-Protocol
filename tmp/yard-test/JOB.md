# Does the new yard work?

About 40 minutes. A test plays through the hangar's new yard by itself. You start it, keep what it prints and take pictures.

**Rules.** Work only in local copies. Never open, change, save or publish the shared place. Upload nothing. **Before you open a Studio window:** drive C needs at least 20 GB free, and at most four other Studio windows may be open. If that isn't so, stop and say it. Open one window, and close only that one at the end. No frame rate is measured here, so it can run beside other tests.

1. New temporary folder. `git fetch origin tmp/yard-test`, `git archive origin/tmp/yard-test | tar -x -C <folder>/repo`.
2. In `<folder>/repo`: `~/.rokit/bin/rojo.exe build -o ../code.rbxl`, then
   `lune run tmp/yard-test/place.luau ../map.rbxl ../code.rbxl ../yard.rbxl`. `map.rbxl` is a copy of the map of the earlier runs, from before any change to the hangar (`scratchpad\pr1181\map.rbxl`).
3. Open `yard.rbxl`. In the Edit session: `return require(game.ReplicatedStorage.YardTrial.setup)()`. It takes a few minutes, and if the tool gives up waiting, run it in a `task.spawn` and print the answer. Keep the whole answer. If it stops with an error, send me the error right away.
4. Pictures in Edit: from 6,000 studs above the hangar's middle straight down, and from a gate to the stage. The hangar's middle is the attribute `HangarMiddle` of `SoloYard`. The arena is only a flat stand-in, 16,200 studs beside it.
5. Save the file under the same local name, start Play, and wait for `YARDTEST RESULT done` (about 10 minutes). Keep every YARDTEST line and every red error or warning that isn't from Roblox itself, with its time. If a test stops, let the rest run.
6. Still in Play, set attributes on Workspace **on the server's side**:
   - `YardMech = "giant"`, wait for "the mech is out in the yard", then `YardCrowd = true`. Then `YardView` = 1 to 8, a picture of each, after 6 seconds, 1600 wide. Then `YardView = 0` and a picture of what the pilot sees.
   - `SlowRise = 60`, then `YardStart = true`. Take a picture every 2 seconds from the start on until the lift has gone up a third of the way: the hangar, the moment the mech jumps, the shaft, and the way up. I want to see what the pilot sees. No loading screen exists yet, so black or empty frames are what I'm looking for.
   - When it is up: one picture, then `YardEnd = true`, and one of the mech back in its dock.
7. Push the pictures as `.jpg` and all lines as `output.txt` to `tmp/yard-test/result` on a new branch `tmp/yard-test-result`. Close your window. Answer with the FAIL lines first, then what looked wrong in the pictures. No pull request.
