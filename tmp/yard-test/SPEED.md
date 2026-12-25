# How fast is the hangar with 32 mechs? As a part of the joint speed run

About 12 minutes at the highest graphics level, then 6 at level 3 and 6 at level 1. It measures the hangar only. The arena has its own test. It runs in **any local copy** that has the new hangar (`SoloYard.HangarMiddle`) and the code of the one version. Never in the shared place. Nothing else may be in Play on the PC. The hangar comes from the newest `tmp/hangar-place`, at least 0ccc082a.

1. `git archive origin/tmp/yard-test | tar -x -C <folder>`, and there `lune run tmp/yard-test/speed_into.luau <your copy.rbxl> <new.rbxl>`. It adds two scripts and a folder `YardTrial`, nothing else. Without the attribute of step 2 they do nothing, so the same file is good for the arena's test too.
2. Open `<new.rbxl>`. In Edit: `workspace:SetAttribute("YardSpeed", true)`. Highest graphics level for Play. Keep the window in front, at the same size for all runs, and the mouse still.
3. Play and wait for `YARDSPEED RESULT done`. Don't press FIGHT. Keep every YARDSPEED line and every red error, and take one picture during "32 walk in the yard".
4. The same at graphics level 3 and at level 1, each only until the first line that starts with `YARDSPEED 2`, then Stop. One picture at each. Set the level back. The far backdrop and the big screens are drawn there too.
5. Take the attribute away again.

Each line gives frames per second, the slowest 1% of the frames, draws, triangles, memory, and how many mechs and modeled bays were loaded. There are four views (from a gate, behind a big mech, a pilot on the stage, from the dock) in four states (empty, empty without the modeled pieces, 32 parked, 32 walking), all twice.

## What we want to see

| | Highest level | Levels 3 and 1 |
| --- | --- | --- |
| 32 walking, each view | 55 frames per second or more. The arena alone had 56 to 60 with 32 mechs on this PC | 55 or more |
| 32 walking, slowest 1% | 30 or more | 30 or more |
| What the modeled pieces cost ("empty" against "without the look") | at most 5 frames per second | at most 5 |
| Two rounds of the same line | at most 3 apart, else something else ran on the PC | |
| Lines with `FAIL` or `mechs still walk` below 31 of 31 | none | none |

The numbers are goals, nobody has measured the new hangar yet. If a line misses its goal, send all lines to the thread "Place movement parts like Robocraft". It decides what to thin out.

## One look by hand in the same round

After a match, when the results are gone and the window with the match reward is open: press E at the rig to climb in. The window has to close by itself, and FIGHT has to be free to press.
