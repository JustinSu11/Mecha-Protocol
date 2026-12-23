# Job 3: the real film in the local copy

The code is on branch `feat/crate-films` (it contains `feat/crate-promises`).

1. Build a NEW local copy the same way as before (`crate-film-2.rbxl`), with the code of `feat/crate-films` and `FilmTest.client.luau` from this folder as a LocalScript named `FilmTest` in `StarterPlayerScripts.Client`. Close your own old window first, if you need the memory. Never touch a window that isn't yours.
2. Press Play with one player, and wait for `FILM loaded` and the mech in its dock.
3. On the CLIENT: `workspace:SetAttribute("FilmCrate", "Kingpin")`, then `workspace:SetAttribute("FilmPart", "ForbiddenRailgun")`. Wait for `FILM ready`.
4. For each t in 0.3, 0.9, 1.4, 1.6, 2.0, 2.6, 3.0, 3.4, 3.8, 4.05, 4.6, 5.1, 5.25, 5.5, 6.0, 7.0, 8.5: set attribute `FilmAt` = t, wait until `FilmReady` == t, take the picture (1920 x 1080, with GUI), save as `crate-film/out/film/fr_<t with two decimals>.jpg`.
5. The same for `FilmCrate` = "Warden", `FilmPart` = "SiegeCannon" (or any grade 6 part that isn't a gun if that one doesn't exist), t in 0.6, 1.2, 1.8, 2.3, 2.8, 3.3, 4.5, saved as `crate-film/out/film/si_<t>.jpg`.
6. Then the real one: `workspace:SetAttribute("FilmPart", "")`, then `workspace:SetAttribute("FilmPlay", "ForbiddenRailgun")`. Wait for the line `FILM played` and check that the hangar looks normal again.
7. Push the pictures at once to your branch, then send me every Output line with `FILM` and every new error or warning. Keep the playtest open.
