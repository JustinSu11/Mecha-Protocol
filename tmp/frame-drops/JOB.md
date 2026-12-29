# Do the plants and stones come up smoothly now? One Play in a test copy, about 10 minutes

It plays by itself and prints tables. Never touch the shared place, never publish, upload or save to Roblox.

**Before you open anything:** no `RobloxPlayerBeta` process is running, and mouse and keyboard were quiet for 3 minutes (GetLastInputInfo). If not, look again every 3 minutes for at most 30 minutes, then stop and say so. If Justin starts to use the PC during the run, close the test and say so.

1. In a new folder outside the repo, such as `D:/projects/mp-test-place/frame-drops`: `git archive` of `origin/fix/ground-cover-frames` into `live`, and of `origin/tmp/frame-drops` into `tool`. Don't switch branches in the repo itself.
2. `python tool/tmp/frame-drops/instrument.py live/src out/src`, copy `live/default.project.json` into `out`, `rojo build out/default.project.json -o code.rbxl`, then `lune run tool/tmp/frame-drops/place.luau D:/projects/mp-test-place/everything-r/everything-q-test.rbxl code.rbxl frames.rbxl`. If that map file is gone, take the newest one there that has the hangar and the first arena.
3. Open `frames.rbxl` in one Studio window (Studio MCP `open_place`), nothing else running. Play, window in front, highest graphics. Leave mouse and keyboard alone, other windows and builds too.
4. Wait about half a minute for `FRAMELOG ready, press FIGHT`. Press FIGHT, and don't touch the mech: it walks by itself once the match is on, and nobody can hurt it. If the first fight's guide comes up instead of a match, skip it and press FIGHT again.
5. Wait for `FRAMELOG all done`, about 4 minutes after the match began. Take one picture of the game view during a `new` run and one during an `old` run: plants and stones have to stand around the mech in both.
6. Stop, close without keeping the file, delete the folder of step 1.

**Send back:** every line of every `FRAMELOG` table as it is, every red error with its text, and the size of the window. No reading of your own needed. Say also whether the two pictures show about as many plants. If a script error of the tool stops it, fix it once in the copy and say what you changed.
