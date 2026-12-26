# Job 48: the eighth take, one recording that checks everything (local copy, nothing is uploaded or saved in the shared place)

Start only after I wrote "go 48". Rules as in job 47: only our own window is recorded, stop and delete the take if anything else shows or somebody uses
the PC (start after 5 quiet minutes). Never touch, cover, close or record RoomNoita. At most ONE other Studio window open while ours is, 20 GB free on C,
12 GB of memory free, no other window in Play while you record. Graphics quality Level21 for our window only, put back afterwards. Push after each step.

## A. Ready
1. Copy every png of `crate-film/in/pictures` of the newest commit over the ones in `content\crate-film` of the installed Studio (as many as `COUNT.txt`
   says: 329, many are new). Delete the 19 old ones there whose names start with `m2-` or `m2x-`: they are ours, and no longer used.
2. Open `film-job47.rbxl`, replace `KingpinTest` in ReplicatedStorage with the new `crate-film/in/flow/KingpinTest.rbxm` (its md5 is in my message).
   `local film = require(game.ReplicatedStorage.KingpinTest.run)`, `print(film.still(8.6))`. Red lines go into `crate-film/out/48/log.txt`.
3. Stills as jpg into `crate-film/out/48/still-<seconds>.jpg` for: 2.6, 5.25, 7.4, 13.0, 16.27, 19.87, 21.13, 21.6, 22.3, 23.3. Push.

## B. Two whole runs
4. `print(film.play(0, 27.65))` once WITHOUT recording, everything it prints into the log.
5. `print(film.variant("crate", false))`, then record exactly as `play3.mp4` of job 47 (same recorder, h264_nvenc, 60 pictures a second) while
   `print(film.play(0, 27.65))` runs. Save as `crate-film/out/48/play.mp4`, with everything it printed in the log. **Push at once** and tell me.
6. `print(film.variant("crate", true))`, record again the same way: `play2.mp4`, with its log. Push.

## C. One short run with another light, to compare
7. `print(film.variant("far", false))`, record `print(film.play(7.9, 17.4))` as `far.mp4`. Push.
8. `film.off()`, save as `film-job48.rbxl`, close our window, tell me the end time.
9. Clean up what this job and job 47 made on the PC and nobody needs once it is pushed: `film-job47.rbxl`, its recordings, stills and other temporary files of
   jobs 47 and 48. Keep `film-job48.rbxl` and the pictures in `content\crate-film`. Leave everything of older jobs alone.
