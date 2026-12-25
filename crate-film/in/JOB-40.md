# Job 40: a short look at three things that glow or throw hard shadows (local copy, about 8 minutes)

Rules as in job 39: only our own window, start after 5 quiet minutes, stop if somebody uses the PC, never touch RoomNoita, nothing is uploaded,
nothing is saved in the shared place. The pictures in `content\crate-film` stay as they are. No film recording this time, only stills.

1. Open `film-job39.rbxl`. Delete the old `KingpinTest` in ReplicatedStorage and put in the new `crate-film/in/flow/KingpinTest.rbxm`.
   `local film = require(game.ReplicatedStorage.KingpinTest.run)`
2. `print(film.still(22.65))`, then `print(film.bay())`: the whole text goes into `crate-film/out/40/bay.txt`.
3. The moment stays. For each name: `print(film.probe(name))`, wait 1 second (for `precise` 5 seconds), save the viewport as
   `crate-film/out/40/probe-<name>.jpg`. Names: `plain`, `backdrop`, `glow`, `lights`, `sun`, `mirror`, `precise`. End with `film.probe("plain")`.
   Question: in which of them do the salmon-red walls inside the bays 32, 01 and 02 disappear?
4. `print(film.tune(26, 1, 5))`, still as `tune-26-1-5.jpg`, then `film.probe("lampshadows")`, still as `tune-26-1-5-noshadow.jpg`, then
   `film.probe("plain")`. The same with `film.tune(26, 1, 9)`.
5. `film.off()`, close our window without saving. Push to `claude/project-thread-ga7uxz`, tell me what you saw and the end time.
