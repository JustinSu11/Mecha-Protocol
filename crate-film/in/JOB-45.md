# Job 45: the fifth take of the whole film (replaces job 44, which never ran; local copy, nothing is uploaded or saved in the shared place)

Start only after I wrote "go 45". Rules as in job 43: only our own window is recorded, stop and delete the take if anything else shows or somebody uses
the PC (start after 5 quiet minutes, part A may run minimized right away). Never touch, cover, close or record RoomNoita. At most ONE other Studio
window open while ours is, 20 GB free on C, 12 GB of memory free, no other window in Play while you record. Push after each step.

## A. Stills
1. Empty `content\crate-film` of the installed Studio and copy every png of `crate-film/in/pictures` of the newest commit into it (as many as
   `COUNT.txt` says), and `crate-film/in/pane/pane.mesh`.
2. Open `film-job43.rbxl`, replace `KingpinTest` in ReplicatedStorage with the new `crate-film/in/flow/KingpinTest.rbxm`.
   `local film = require(game.ReplicatedStorage.KingpinTest.run)`, `print(film.still(8.6))`. Red lines go into `crate-film/out/45/log.txt`.
3. Stills as jpg into `crate-film/out/45/still-<seconds>.jpg` for: 2.0, 2.8, 3.8, 6.2, 16.7, 17.6, 18.2, 18.6, 19.5, 19.85, 20.3, 21.3, 21.9, 22.8, 23.1, 24.0, 26. Push.
4. `EditQualityLevel` to `Level03`, stills `weak3-<seconds>.jpg` for 2.0, 16.7 and 23.2, then back to what it was. Push.

## B. The film
5. `print(film.play(0, 27.65))` once WITHOUT recording, everything it prints into the log.
6. If you can, hide the View Selector cube (View tab) in this window for the take. Record as in job 43, then `print(film.play(0, 27.65))`.
   Save as `crate-film/out/45/play.mp4`, crf 18 or better, everything it returned in the log. **Push at once** and tell me.
7. Write into the log how much memory the Studio process uses before `film.play` and right after it.
8. `film.off()`, save as `film-job45.rbxl`, put the cube back, close our window, tell me the end time.
