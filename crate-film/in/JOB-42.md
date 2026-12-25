# Job 42: can a sky be a mesh that weak devices draw too? (local copy, nothing is uploaded or saved in the shared place)

Rules as in job 41. About 5 minutes, works from the minimized window. If somebody uses the PC, close the window and tell me.

1. Copy `crate-film/in/pane/pane.mesh` and `pane-chart.png` into `content\crate-film` of the installed Studio.
2. `film.off()`. Put `crate-film/in/pane/pane-test.luau` as a ModuleScript `PaneTest` into ReplicatedStorage.
   `local test = require(game.ReplicatedStorage.PaneTest)`, `print(test.on())`.
3. For each of these: `print(test.show(level, exposure, sun))`, wait 2 seconds, still as PNG `crate-film/out/42/<level>_<exposure>_<sun>.png`:
   (21, 0, 0) (21, 0, 3) (21, -1, 3) (21, 1, 3) (3, 0, 3) (1, 0, 3)
4. The first line and all red lines into `crate-film/out/42/log.txt`. Push, tell me in one line which of the six squares show the chart at level 21, 3 and 1.
5. `test.off()`. Leave the window open and minimized for ten more minutes if nobody comes back, because a second round may follow.
