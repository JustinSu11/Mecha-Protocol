# Job 32: the sun, and the light once more with weaker lamps (local copy, Edit, nothing is uploaded)

Same rules for recording. **B matters most.** If time runs out before 08:00 UTC, leave out A.

## Prepare
1. `run.off()`. Copy `crate-film/in/pictures` into `content\crate-film` again. Many have changed under the same name (all `sky-*`, `gold-*`, `gun-*`, `build-*`, `m1-*`, `m2-*`), new are `sky-day6` to `sky-day8`, `dusk-1`, `dusk-2`, `glint-1`. Gone are `sun`, `disc`, `corona-1`, `corona-2`. Studio keeps old pictures in memory, so it needs a restart with the saved file.
2. Put in the new `KingpinTest` (`crate-film/in/full/KingpinTest.rbxm`), or the sources of `player`, `run`, `study` **and the values in `Data/plates`** if that is quicker (a new entry `glint`).
   The film now plays in front of bay 02, one bay over. Lock all parts, as you did.

## A. Stills, 2 minutes
3. `run.still(<seconds>)`, png of the viewport as `crate-film/out/32/still-<seconds>.png`: 0.02, 0.9, 1.7, 2.3, 2.6, 4.4, 5.9, 7.3, 25. Push them at once, red lines into `crate-film/out/32/log.txt`.

## B. The light, about 2 minutes of recording
4. `run.study()` exactly as last time (141 setups now, the default glow is off as you found), as `crate-film/out/32/study.mp4` with the lines in `study.txt`. Read the squares back once more, that check was very useful.

Push, tell me, and close Studio when B is pushed: save the file first, so that the next round starts faster. Then the other thread can have the PC.
