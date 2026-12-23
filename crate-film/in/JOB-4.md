# Job 4: four new test pictures (local copy only)

1. Read-only: list the files in the Studio install's `content/textures/particles` folder (names and sizes). Put the list in `crate-film/out/particles.txt`.
2. Same local copy as before (crate-film-2, dock 20). Run `setup.luau` in Edit if FilmSkies is missing. Put `ForgeStills.client.luau` next to the client scripts as a LocalScript named ForgeStills (turn ThemeStills and FilmTest off), and press Play.
3. On the client set `workspace:SetAttribute("Still", name)` for `sheet`, `forge1`, `forge2`, `forge3`. Wait until attribute `StillReady` is the same name (building hundreds of pieces can take a while), then take a 1920 x 1080 picture of the viewport as before.
4. Push the pictures as `crate-film/out/{sheet,forge1,forge2,forge3}.jpg` to the same branch as before.
5. Send me every Output line that starts with `STILL` and any new error. Keep the playtest open for the next round.
