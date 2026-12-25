# Job 43: the fourth take of the whole film (local copy, nothing is uploaded, nothing is saved in the shared place)

Start only after I wrote "go 43". Rules as in job 41: only our own window is recorded, stop and delete the take if anything else shows or somebody
uses the PC (start after 5 quiet minutes). Never touch, cover, close or record RoomNoita. At most ONE other Studio window open while ours is, 20 GB
free on C, 12 GB of memory free, no other window in Play while you record. About 15 minutes, in this order, push after each step. Part A works from
a minimized window, only part B needs our window in front.

## A. Stills
1. Empty `content\crate-film` of the installed Studio and copy every png of `crate-film/in/pictures` of the newest commit into it. The count has to be
   the number in `crate-film/in/pictures/COUNT.txt`.
   Then copy `crate-film/in/pane/pane.mesh` into it too: the sky for weak devices needs it.
2. Open `film-job41.rbxl` (or `film-job39.rbxl` if there is none). Delete the old `KingpinTest` in ReplicatedStorage and put in the new
   `crate-film/in/flow/KingpinTest.rbxm`. `local film = require(game.ReplicatedStorage.KingpinTest.run)`, then `print(film.still(8.6))`.
   It takes a few seconds longer than in job 41. Red lines go into `crate-film/out/43/log.txt`. If pictures are missing or red lines name a picture, stop and tell me their names.
3. Stills as jpg into `crate-film/out/43/still-<seconds>.jpg` for: 15.5, 15.7, 15.9, 16.1, 16.3, 16.5, 20, 21, 21.3, 21.6, 22.5, 22.6, 22.7, 22.8, 22.9, 23.2, 26,
   0.5, 2.0, 8.6, 14.1. **Push at once** and go on, don't wait for me.
4. Weak devices: `settings().Rendering.EditQualityLevel` to `Enum.QualityLevel.Level01`, then stills `weak1-<seconds>.jpg` for 0.5, 2.0, 3.3, 5.5, 8.6, 16.1, 22.7,
   26. The same with `Level03` as `weak3-<seconds>.jpg`. Then put the setting back to what it was. Push.

## B. The film
5. `print(film.play(0, 27.65))` once WITHOUT recording. Put everything it prints and returns in the log: it now says for every slow picture how long
   our own code took.
6. Record the viewport at full size and 60 pictures a second (start the recording first), then `print(film.play(0, 27.65))`.
   Save as `crate-film/out/43/play.mp4`, crf 18 or better, everything it returned in the log. **Push at once** and tell me.
7. `film.off()`, save as `film-job43.rbxl`, close our window, tell me the end time.
