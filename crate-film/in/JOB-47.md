# Job 47: the seventh take of the whole film (local copy, nothing is uploaded or saved in the shared place)

Start only after I wrote "go 47". Rules as in job 46: only our own window is recorded, stop and delete the take if anything else shows or somebody uses
the PC (start after 5 quiet minutes). Never touch, cover, close or record RoomNoita. At most ONE other Studio
window open while ours is, 20 GB free on C, 12 GB of memory free, no other window in Play while you record. Push after each step.

## A. Stills
1. Copy every png of `crate-film/in/pictures` of the newest commit over the ones in `content\crate-film` of the installed Studio (as many as
   `COUNT.txt` says: 286; about 50 of them changed since job 46), and `crate-film/in/pane/pane.mesh`.
2. Open `film-job46.rbxl`, replace `KingpinTest` in ReplicatedStorage with the new `crate-film/in/flow/KingpinTest.rbxm`.
   `local film = require(game.ReplicatedStorage.KingpinTest.run)`, `print(film.still(8.6))`. Red lines go into `crate-film/out/47/log.txt`.
3. Stills as jpg into `crate-film/out/47/still-<seconds>.jpg` for: 2.0, 2.3, 3.05, 6.4, 8.4, 8.6, 8.9, 14.7, 15.2, 16.1, 20.35, 20.9, 21.1, 21.3, 23.85, 24.55. Push.

## B. The film
4. `print(film.play(0, 27.65))` once WITHOUT recording, everything it prints into the log. It now also prints one line `GAPS in ms` for each second: all of them into the log.
5. Record exactly as `play2.mp4` of job 46 (same recorder, h264_nvenc), 60 pictures a second, then `print(film.play(0, 27.65))`.
   Save as `crate-film/out/47/play.mp4`, everything it printed in the log. **Push at once** and tell me.
6. A second recorded run the same way, `play2.mp4`, with its log. Push.
7. `film.off()`, save as `film-job47.rbxl`, put the cube back if you hid it, close our window, tell me the end time.

## C. Once more with the right kit
The `KingpinTest.rbxm` of da176d3e was still the old one (my mistake). Its md5 now has to be the one I send you.
8. Copy `crate-film/in/pictures/sun.png` over the one in `content\crate-film` (new since da176d3e). In `film-job47.rbxl` replace `KingpinTest` with the new `crate-film/in/flow/KingpinTest.rbxm`. The other pictures stay as they are.
9. Stills 3.0, 9.6 and 24.65 as `still-c-<seconds>.jpg`, then one recorded run like `play2.mp4`: `play3.mp4`, with its log. Push, tell me. Then a second one, `play4.mp4`. Push.
10. Step 7 as above.
