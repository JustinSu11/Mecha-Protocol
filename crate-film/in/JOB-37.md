# Job 37: the film without cuts, only its solid things: every light alone, then 18 stills (local copy, Edit, nothing is uploaded)

Rules for recording as in job 32: only our own window, stop and delete the take if anything else shows or somebody uses the PC. Never touch RoomNoita.
At most ONE other Studio window open while ours is, 20 GB free on C, and no other window in Play during step 3.

1. Open `film-job35.rbxl` (or `film-job32.rbxl` if that one was never saved). Delete the old `KingpinTest` in ReplicatedStorage and put in
   `crate-film/in/flow/KingpinTest.rbxm` (new: it plays the game's own film code). The pictures in `content\crate-film` stay as they are, this job
   only needs the ones named `gold-..`, `gun-..`.
2. `local film = require(game.ReplicatedStorage.KingpinTest.run)`, then `print(film.solid(8.6))`. The first call takes about a minute (257 meshes).
   Crate, broken ground and yard should stand there, without fire or smoke. Red lines of the output go into `crate-film/out/37/log.txt`.
3. Record the viewport at full size and 60 pictures a second, start the recording first, then `print(film.study())`. It takes about 2 minutes and 20
   seconds and shows 213 setups, with eight black or white squares in the lower left corner. Save as `crate-film/out/37/study.mp4`, high quality
   (crf 16 or better), and the printed lines as `study.txt`. **Push at once.**
4. `film.solid(<seconds>)` and a png of the viewport as `crate-film/out/37/solid-<seconds>.png` for: 0.5, 1.8, 2.6, 3.3, 4.4, 5.9, 7.2, 7.7, 8.6, 10.6,
   12.2, 13.2, 15.2, 16.4, 18.8, 20.4, 21.8, 22.9, 24.2, 26. Push.
5. `film.off()`. Check that `workspace.SoloYard` has as many descendants as before step 2. Save as `film-job37.rbxl`, close our window, tell me.
