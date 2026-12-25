# Job 29: the whole Kingpin film, built in Roblox itself (local copy only). Replaces job 28

**What this is.** In the crate thread there was a decision card (cmsg_013YcjdT15FMYMxk1Hmrfr8t7Tp3DBQWtDQToAeAaQsdVd): show the finished Kingpin film as a video for 2,000 Robux, or rebuild it. Option C was "Rebuild it in Roblox for free". Justin answered that card on 12-25 at 02:44 UTC, typed: "C, I think you can find a way to make it good" (cmsg_013YcjdT15FMYMxk1Hmrfr8t3kzwi3tycb6pTuCXV3yGD2). So: nothing is uploaded, nothing is published, no Robux are spent, the shared place isn't touched. Everything happens in a local copy, with files in the Studio install and with meshes made in memory, like the hangar's looks.

**Recording rule, as before:** only the Studio window. If Justin uses the PC, or anything else shows in the picture, stop, delete that take and tell me. Studio has to be in front to draw, so don't start while he is using the PC. At most one other Studio window open, 20 GB free on C, no other window in Play.

## Prepare, without opening Studio
1. Copy everything in `crate-film/in/pictures` into `content\crate-film` of the Studio install (new files since job 28).
2. The hangar's local copy, as in `tmp/hangar-play/JOB.md` on the branch `tmp/hangar-play` (its newest commit has the IDs of all uploads): a fresh folder, `git archive` of that branch into `<folder>/repo`, `rojo build -o ../code.rbxl`, `map.rbxl` as in its earlier looks, then `lune run tmp/hangar-play/place.luau ../map.rbxl ../code.rbxl ../play.rbxl` **without** a fourth file.
3. `lune run crate-film/in/full/add.luau <folder>/play.rbxl crate-film/in/full/KingpinTest.rbxm <folder>/film-job29.rbxl`. It says `wrote ... 23 texts`.
4. Tell me when it's there.

## With Studio, about 15 minutes, everything in Edit, never Play
5. Open `film-job29.rbxl`. `execute_luau` in Edit: `return require(game.ReplicatedStorage.HangarPlay.setup)()`. If it runs too long for the tool, start it with `task.spawn` and print the answer. Keep the answer.
6. Viewport as large as the screen allows, 16 by 9 if you can, graphics quality 21.
7. `task.spawn(function() print("FILM", require(game.ReplicatedStorage.KingpinTest.run).still(8.6)) end)`. The first call makes 257 meshes in memory, so give it up to 3 minutes. Then take a picture of the viewport and **push it at once** as `crate-film/out/full/still-8.6.png`, with every red line in `log.txt`. If it errors, push the error, tell me, and leave Studio open: I will send a fix within minutes.
8. The whole film: start recording first, 60 pictures a second, then
   `task.spawn(function() print(require(game.ReplicatedStorage.KingpinTest.run).play(0, 27.65)) end)`
   It is black for about 6 seconds while it loads, then runs 27.65 seconds, and prints a line that starts with `FILM`. Save as `crate-film/out/full/film-1.mp4` (h264, crf 18 or better) and push.
9. Stills, each `run.still(<seconds>)`, wait 3 seconds, LOSSLESS png of only the viewport as `still-<seconds>.png`: 0.5, 1.7, 2.6, 3.2, 4.4, 5.9, 7.3, 7.7, 10.6, 11.6, 12.5, 13.2, 15.2, 16.4, 17.2, 18.6, 19.5, 20.4, 21.8, 23, 25. Push.
10. The same with other light, `run.still(<seconds>, "B")` and `"C"`, as `still-<seconds>-B.png`: 4.4, 8.6, 13.2, 20.4, 25. Push.
11. `run.chart("sky")`, picture `chart-sky.png`, `run.unchart()`. The same with `"card"` and `"gui"`. Push.
12. Leave Studio open if nobody else needs the PC, and tell me. I will send new numbers for the light within a few minutes. If somebody needs it, close it without saving.
