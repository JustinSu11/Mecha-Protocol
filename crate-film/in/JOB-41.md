# Job 41: the third take of the whole film (local copy, nothing is uploaded, nothing is saved in the shared place)

**It replaces job 40: don't run that one any more.** Start only after I wrote "go 41". Rules as in job 39: only our own window is recorded, stop and
delete the take if anything else shows or somebody uses the PC (start after 5 quiet minutes). Never touch, cover, close or record RoomNoita. At
most ONE other Studio window open while ours is, 20 GB free on C, no other window in Play while you record. About 25 minutes, in this order,
push after each step. Part A works from a minimized window, only part B needs our window in front.

## A. Stills
1. Empty `content\crate-film` of the installed Studio and copy every png of `crate-film/in/pictures` of the newest commit into it. The count has to be
   the number in `crate-film/in/pictures/COUNT.txt` (207).
2. Open `film-job39.rbxl`. Delete the old `KingpinTest` in ReplicatedStorage and put in the new `crate-film/in/flow/KingpinTest.rbxm`.
   Switch the View Selector (the small cube at the top right of the viewport, View tab) off, and on again when the job is over.
   `local film = require(game.ReplicatedStorage.KingpinTest.run)`, then `print(film.still(8.6))`. Red lines go into `crate-film/out/41/log.txt`.
   If pictures are missing or red lines name a picture, stop and tell me their names.
3. Stills as jpg into `crate-film/out/41/still-<seconds>.jpg` for: 22.4, 22.5, 22.6, 22.7, 22.8, 22.9, 23.2, 24.2, 26, 0.5, 1.4, 2.0, 2.4, 3.3, 3.8, 14.5, 14.8,
   15.2, 15.9, 16.1, 16.4, 16.8, 17.2, 17.5, 19.5, 19.7, 20.4. **Push at once** and go on, don't wait for me.
   Tell me in one line: do the walls inside the bays 32, 01 and 02 still glow red between 22.4 and 22.8?
4. Lamps of the last picture: stills as png `crate-film/out/41/lamps-<gun>-<fill>.png`, each after `print(film.lamps(26, gun, fill))`:
   (4.5, 2) (4.5, 4) (4.5, 8) (3, 4) (7, 4) (4.5, 0). Push.
   Then the air of the yard, with and without: for 8.6, 14.8 and 26 each `print(film.still(seconds))`, `print(film.probe("noair"))`, wait 1 second, still as
   `noair-<seconds>.jpg`, `film.probe("plain")`. Push.
5. Weak devices: `settings().Rendering.EditQualityLevel` to `Enum.QualityLevel.Level01`, then stills `weak1-<seconds>.jpg` for 2.0, 3.3, 8.6, 16.1, 22.7, 26. The
   same with `Level03` as `weak3-<seconds>.jpg`. Then put the setting back to what it was. Push.

## B. The film
6. `print(film.play(0, 27.65))` once WITHOUT recording. Put the returned line in the log.
7. Record the viewport at full size and 60 pictures a second (start the recording first), then `print(film.play(0, 27.65))`.
   Save as `crate-film/out/41/play.mp4`, crf 18 or better, the returned line in the log. **Push at once** and tell me.
8. `film.off()`, View Selector on again, save as `film-job41.rbxl`, close our window, tell me the end time.
