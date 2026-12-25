# Job 35: the film with the measured light: stills, then the whole film once (local copy, Edit, nothing is uploaded)

Same rules for recording as in job 32: only our window, stop and delete the take if anything else shows or somebody uses the PC. Never touch RoomNoita.
At most ONE other Studio window open while ours is, 20 GB free on C, and no other window in Play during step 4.

## Prepare
1. Copy `crate-film/in/pictures` into `content\crate-film`: first delete the old pictures there, because many old sheets are gone. Every sheet is 1024 now, there are more of them (`dusk-1` to `dusk-8`, `build-1` to `build-15` ...).
2. Open `film-job32.rbxl`. Replace the whole `KingpinTest` with `crate-film/in/full/KingpinTest.rbxm` (light, sheets and the values in Data/plates changed). Lock all parts, as you did.
   If you built the rbxm in differently before: `player`, `run`, `study`, `Data/plates` are what changed.

## A. Stills, about 2 minutes
3. `run.still(<seconds>)`, png of the viewport as `crate-film/out/35/still-<seconds>.png`: 0.02, 1.7, 2.6, 3.4, 4.4, 5.9, 7.3, 7.7, 8.6, 10.6, 12.3, 13.2, 14.4, 15.4, 16.6, 18.6, 19.6, 20.4, 21.8, 22.9, 24.1, 26. Red lines of the output into `crate-film/out/35/log.txt`. **Push them at once.**

## B. The whole film, 45 seconds
4. `run.play(0, 27.65)` recorded as last time, as `crate-film/out/35/film.mp4`, and the line it prints into `log.txt`. Push.

Then `run.off()`, check in the Explorer that `workspace.SoloYard` is complete again (the film takes some pieces out of the world and puts them back: compare the number of descendants before the first still and after `run.off()`, write both into log.txt), save the file as `film-job35.rbxl`, close our window, tell me.
