# Job 38: the whole film without cuts, with all its pictures (local copy, nothing is uploaded, nothing is saved in the shared place)

**Start only after I wrote "go 38".** Rules for recording as in jobs 32 and 37: only our own window, stop and delete the take if anything else
shows or somebody uses the PC (start after 5 quiet minutes). Never touch, cover or record RoomNoita. At most ONE other Studio window open while
ours is, 20 GB free on C, and no other window in Play while you record.

1. Empty `content\crate-film` of the installed Studio and copy every png of `crate-film/in/pictures` of the newest commit into it (list the count
   in your notes, it has to be the number at the end of `crate-film/in/pictures/COUNT.txt`).
2. Open `film-job37.rbxl`. Delete the old `KingpinTest` in ReplicatedStorage and put in the new `crate-film/in/flow/KingpinTest.rbxm`.
   `local film = require(game.ReplicatedStorage.KingpinTest.run)`, then `print(film.still(8.6))`. Red lines go into `crate-film/out/38/log.txt`.
   If pictures are missing or red lines name a picture, stop and tell me their names.
3. Stills as jpg into `crate-film/out/38/still-<seconds>.jpg` for: 0.5, 1.8, 2.4, 2.7, 2.9, 3.3, 4.4, 5.0, 5.5, 6.4, 7.2, 7.7, 8.2, 8.6, 10.6, 12.2, 13.0,
   13.6, 15.2, 16.0, 16.4, 17.1, 18.0, 18.8, 20.4, 21.8, 22.1, 22.4, 22.6, 22.9, 23.2, 24.2, 26. **Push at once**, I look at them while you go on.
4. Record the viewport at full size and 60 pictures a second (start the recording first), then `print(film.play(0, 27.65))`. It is 1 second black,
   the film, 1 second black, and it returns the frame rate. Run it once without recording before, so that every picture is loaded.
   Save as `crate-film/out/38/play.mp4`, crf 18 or better, and the returned line in the log. Push.
5. `film.off()`, save as `film-job38.rbxl`, close our window, tell me.
