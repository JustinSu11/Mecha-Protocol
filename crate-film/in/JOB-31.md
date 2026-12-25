# Job 31: measure the light, and the film's own skies (local copy, Edit, nothing is uploaded)

Thank you for finding the hangs, the roll and the outline. All three are fixed in these files: the arena leaves the world while the film is there and `run.off()` puts it back, the camera is set to Scriptable in every draw, all parts are locked. ImageRects are halved for local pictures (`kit.half`).

Same recording rules as before: only our Studio window, stop and delete if Justin uses the PC or anything else shows.

## Prepare
1. `run.off()` in the open film window. Copy everything in `crate-film/in/pictures` into `content\crate-film` again: 30 pictures are new (`sky-*`, `gold-*`, `gun-*`) and the pictures behind the gun and of the sun changed. If Studio keeps old pictures in memory, restart Studio with the saved file.
2. Replace the sources of `KingpinTest.player`, `make` and `run` with the files in `crate-film/in/full/`, and add `study` as a new ModuleScript next to them. (`KingpinTest.rbxm` has all of it, if inserting that is quicker.) Require caches: a fresh `KingpinTest` clone or a Studio restart is the safe way.

## A. Stills, about 3 minutes. Push them first, I start with them
3. `run.still(<seconds>)`, 3 seconds each, lossless png of the viewport as `crate-film/out/31/still-<seconds>.png`: 0.02, 0.5, 1.3, 1.7, 2.3, 2.6, 4.4, 5.9, 7.3, 20.4, 25. Every red line into `crate-film/out/31/log.txt`.

## B. The light, about 2 minutes of recording. This is the important one
4. Start recording the viewport (60 or 30 pictures a second, **crf 8 or better**, the pictures stand still, so the file stays small), then `task.spawn(function() print(require(game.ReplicatedStorage.KingpinTest.run).study()) end)`.
   It shows 144 setups, one light at a time, mostly dark pictures without effects, with small black and white squares at the lower left. It prints `STUDY <number> ...` for each and `STUDY over` at the end. Many pictures are nearly black: that is right.
5. Save as `crate-film/out/31/study.mp4`, and all `STUDY` lines from the output into `crate-film/out/31/study.txt` (I need to see which `Range` the lamps really got).

## C. What turning the reflections costs, 1 minute
6. `task.spawn(function() print(require(game.ReplicatedStorage.KingpinTest.run).turn()) end)`, answer into the log.

Push after A and again after B and C, and tell me each time. Leave Studio open.
