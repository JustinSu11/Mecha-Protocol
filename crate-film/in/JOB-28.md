# Job 28 (second version, 03:20 UTC): first two shots of the Kingpin film, built in Roblox itself (local copy only)

**What this is.** In the crate thread there was a decision card (cmsg_013YcjdT15FMYMxk1Hmrfr8t7Tp3DBQWtDQToAeAaQsdVd): show the finished Kingpin film as a video for 2,000 Robux, or rebuild it. Option C was "Rebuild it in Roblox for free". Justin answered that card on 12-25 at 02:44 UTC, typed: "C, I think you can find a way to make it good" (cmsg_013YcjdT15FMYMxk1Hmrfr8t3kzwi3tycb6pTuCXV3yGD2). So: nothing is uploaded, nothing is published, no Robux are spent, the shared place isn't touched. Everything here happens in a local copy with files in the Studio install, like jobs 20 to 27.

**Recording rule, as before:** only the Studio window. If Justin uses the PC, or anything else shows in the picture, stop, delete that take and tell me. Studio has to be in front to draw, so don't start while he is using the PC.

## Prepare, without opening Studio
1. Copy everything in `crate-film/in/pictures` into `content\crate-film` of the Studio install.
2. Take the `film-job27.rbxl` you have (or make it again from `feat/crate-films` 19b10eaa) as `film-job28.rbxl`. Tell me when both are there and whether Justin is using the PC (seconds since the last key or mouse input).

## With Studio, about 10 minutes
3. In Edit, add `crate-film/in/FilmFall.client.luau` as a LocalScript `FilmFall` into the Client folder of StarterPlayerScripts, next to `CrateModels`. Press Play and wait for `FILM test ready`. Make the viewport as large as the screen allows, 16 by 9 if you can, with graphics quality 21.
4. On the client, set the attribute `FilmTest` on workspace to each of these, wait until the attribute `FilmReady` says the same words, and save a LOSSLESS png of only the viewport as `crate-film/out/fall/<words with - for spaces>.png`:
   - `chart-sky`, `chart-card`, `chart-gui`
   - `still A 0.3`, `still A 1.4`, `still B 1.4`, `still C 1.4`, `still D 1.4`, `still D 0.3`, `still D 2.2`, `still D 3.0`, `still D 3.5`
5. Then `play D`: start recording first, 60 pictures a second. `FilmReady` turns to `rolling`, then to `play D` when it is over. Save as `crate-film/out/fall/play-D.mp4`.
6. Push after step 4 already, and again after step 5, with every line that starts with `FILM` and every warning about pictures or sheets in `crate-film/out/fall/log.txt`.
7. Leave Studio open for the next round if nobody else needs the PC, and tell me. I will send new numbers for the lamps within a few minutes.
