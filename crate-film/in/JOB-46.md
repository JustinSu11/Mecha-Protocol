# Job 46: the sixth take of the whole film (local copy, nothing is uploaded or saved in the shared place)

Start only after I wrote "go 46". Rules as in job 45: only our own window is recorded, stop and delete the take if anything else shows or somebody uses
the PC (start after 5 quiet minutes). Never touch, cover, close or record RoomNoita. At most ONE other Studio
window open while ours is, 20 GB free on C, 12 GB of memory free, no other window in Play while you record. Push after each step.

## A. Stills
1. Empty `content\crate-film` of the installed Studio and copy every png of `crate-film/in/pictures` of the newest commit into it (as many as
   `COUNT.txt` says: 285), and `crate-film/in/pane/pane.mesh`.
2. Open `film-job45.rbxl` (or `film-job43.rbxl`), replace `KingpinTest` in ReplicatedStorage with the new `crate-film/in/flow/KingpinTest.rbxm`.
   `local film = require(game.ReplicatedStorage.KingpinTest.run)`, `print(film.still(8.6))`. Red lines go into `crate-film/out/46/log.txt`.
3. Stills as jpg into `crate-film/out/46/still-<seconds>.jpg` for: 2.85, 3.35, 3.8, 7.55, 8.1, 14.1, 16.26, 18.4, 18.8, 19.6, 21.3, 21.9, 22.1, 22.78, 22.9. Push.

## B. The film
4. `print(film.play(0, 27.65))` once WITHOUT recording, everything it prints into the log. It now also prints a line `MEMORY ...` and three lines `SLOWEST by ...`: all of them into the log.
5. Hide the View Selector cube in this window for the take. Record as in job 45, 60 pictures a second, then `print(film.play(0, 27.65))`.
   Save as `crate-film/out/46/play.mp4`, crf 18 or better, everything it printed in the log. **Push at once** and tell me.
   If the recording itself dropped more than 1 in 20 pictures (compare ffprobe's count with 60 a second), record once more with a faster
   encoder (`-preset ultrafast`, or the graphics card's own encoder) and push that one too, as `play2.mp4`.
6. Write into the log how much memory the Studio process uses before `film.play` and right after it.
7. `film.off()`, save as `film-job46.rbxl`, put the cube back, close our window, tell me the end time.
