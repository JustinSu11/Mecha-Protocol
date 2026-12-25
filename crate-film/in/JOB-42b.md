# Job 42b: how bright a mesh in the sky gets in the light of the film (same window as job 42, about 4 minutes)

Rules as in job 42. If somebody uses the PC, close the window and tell me. Nothing is uploaded or saved in the shared place.

1. `content\crate-film` has to hold `pane.mesh`, `pane-chart.png` and the film's pictures of job 41. `ReplicatedStorage.KingpinTest` is the kit of job 41
   (if this place has none, put `crate-film/in/flow/KingpinTest.rbxm` in).
2. Put `crate-film/in/pane/pane-light.luau` as a ModuleScript `PaneLight` into ReplicatedStorage. `settings().Rendering.EditQualityLevel` to Level03.
   `local test = require(game.ReplicatedStorage.PaneLight)`
3. For each of these: `print(test.show(seconds, name))`, wait 1 second, still as `crate-film/out/42b/<seconds>-<name>.png`. Each printed line and all
   red lines into `crate-film/out/42b/log.txt`:
   0 day, 0.6 day, 1.0 day, 1.4 day, 1.8 day, 2.2 day, 2.7 day, 3.3 ahead, 3.3 aside, 4.5 ahead, 5.5 ahead, 5.5 aside, 5.5 top, 7 ahead, 7 top, 8.6 ahead, 8.6 aside,
   10.5 ahead, 13 ahead, 15 ahead, 15 top, 16.2 ahead, 16.2 aside, 16.2 top, 23 show, 23 ahead, 24 show, 26 show, 26 aside, 26 top
4. `test.off()`. Push, tell me in one line. Then close the window.
