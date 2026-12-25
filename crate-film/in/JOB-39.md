# Job 39: the second take of the whole film (local copy, nothing is uploaded, nothing is saved in the shared place)

**Start only after I wrote "go 39".** Rules as in job 38: only our own window is recorded, stop and delete the take if anything else shows or
somebody uses the PC (start after 5 quiet minutes). Never touch, cover, close or record RoomNoita. At most ONE other Studio window open while ours
is, 20 GB free on C, no other window in Play while you record. We have about 10 minutes, so do the steps in this order and push after each one.

1. Empty `content\crate-film` of the installed Studio and copy every png of `crate-film/in/pictures` of the newest commit into it. The count has to be
   the number in `crate-film/in/pictures/COUNT.txt` (193). `sun-1` and `sun-2` are gone, `sun` and `sea-1` to `sea-4` are new.
2. Open `film-job38.rbxl`. Delete the old `KingpinTest` in ReplicatedStorage and put in the new `crate-film/in/flow/KingpinTest.rbxm`.
   `local film = require(game.ReplicatedStorage.KingpinTest.run)`, then `print(film.still(8.6))`. Red lines go into `crate-film/out/39/log.txt`.
   If pictures are missing or red lines name a picture, stop and tell me their names.
3. `print(film.play(0, 27.65))` once WITHOUT recording. Put the returned line in the log.
4. Record the viewport at full size and 60 pictures a second (start the recording first), then `print(film.play(0, 27.65))`.
   Save as `crate-film/out/39/play.mp4`, crf 18 or better, the returned line in the log. **Push at once** and tell me.
5. Stills as jpg into `crate-film/out/39/still-<seconds>.jpg` for: 0.5, 1.4, 1.8, 2.4, 2.9, 3.3, 3.8, 5.0, 6.4, 7.2, 8.2, 8.6, 10.6, 13.0, 14.8, 15.2, 16.0,
   16.4, 17.1, 17.5, 18.8, 20.4, 21.8, 22.4, 22.5, 22.6, 22.7, 22.9, 23.2, 24.2, 26, 27.5. Push.
6. Light test, stills as jpg `crate-film/out/39/tune-<seconds>-<glow>-<lamp>.jpg`, each after `print(film.tune(seconds, glow, lamp))`:
   26 with (1,0) (2,0) (3,0) (1,2) (1,5) (2,3), and 20.4 with (1,0) (2,0) (3,0). Push.
7. `film.off()`, save as `film-job39.rbxl`, close our window, tell me the end time.
