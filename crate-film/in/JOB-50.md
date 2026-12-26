# Job 50: the ninth take, one recording with all fixes (local copy, nothing is uploaded or saved in the shared place)

Rules as in job 48: only our own window is recorded, stop and delete the take if anything else shows or somebody uses the PC (start after 5 quiet
minutes). Never touch, cover, close or record RoomNoita. At most ONE other Studio window open while ours is, 20 GB free on C, 12 GB of memory free (if
there is less, first close our window and open the place again), no other window in Play while you record. Graphics quality Level21 for our window only.

1. Copy every png of `crate-film/in/pictures` of the newest commit over the ones in `content\crate-film` of the installed Studio (as many as `COUNT.txt`
   says: 336, about 90 changed, `m1-4` to `m1-10` are new).
2. In our open window (`film-job48.rbxl`) replace `KingpinTest` in ReplicatedStorage with the new `crate-film/in/flow/KingpinTest.rbxm` (its md5 is in my
   message). `local film = require(game.ReplicatedStorage.KingpinTest.run)`, `print(film.still(8.6))`. It prints a line `WIDE <name> ...` for each of 11
   pieces of the yard. Red lines go into `crate-film/out/50/log.txt`; if the film doesn't build, push the words at once and stop.
3. Stills as jpg into `crate-film/out/50/still-<seconds>.jpg` for: 7.6, 8.6, 14.9, 16.2, 22.75, 23.0, 25. Push.
4. `print(film.play(0, 27.65))` once WITHOUT recording, everything it prints into the log.
5. Record exactly as `play2.mp4` of job 48 (same recorder, h264_nvenc, 60 pictures a second) while `print(film.play(0, 27.65))` runs. Save as
   `crate-film/out/50/play.mp4`, with everything it printed in the log. **Push at once** and tell me.
6. `film.off()`, save as `film-job50.rbxl`, delete `film-job48.rbxl` and what this job no longer needs, leave our window open: I look at the recording right away.
   If another thread needs the memory, close our window and tell me.
