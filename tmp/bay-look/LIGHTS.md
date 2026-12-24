# Try five kinds of light on the same bay

The first pictures showed that the light is flat. This compares other lights, so we can pick one. Same rules as JOB.md: only
a local copy in a Studio window of its own, no Play, upload nothing, never open or save the shared place, close only your window.

1. Do steps 1 to 7 of JOB.md again with the newest `origin/tmp/bay-look` (only `view.luau` changed), highest quality level.
   If your folder of the first run is still there, copy the new `view.luau` in and build from there.
2. Move away whatever stands in the picture from outside: `Smelter22` with its smokestack, to ServerStorage.
3. Report once: `Lighting.LightingStyle` (or Technology), `PrioritizeLightingQuality`, `EnvironmentDiffuseScale`,
   `EnvironmentSpecularScale`, and the name, class and numbers of every child of Lighting (tint, contrast, saturation, brightness,
   bloom, haze, color, decay, density).
4. `return require(game.ServerStorage.BayLook.view)("hero", "flat")`, wait 5 seconds, picture. Keep each answer. Then hero in
   `clear`, `sun`, `strong` and `stripes`, then `front`, `wall`, `floor` and `high` in `sun`, then `front` in `strong`.
5. `hero` in `sun` at quality level 1, and `hero` in `sun` at level 4, 7 and 10. Say from which level on the walls are all there. Then
   back to the level you found.
6. While level 1 is on: which parts of Look22 are not drawn? A guess from their Size and distance to the camera is enough: list
   the smallest size that still shows and the largest that doesn't, with their distances.

Pictures as JPEG, at most 1600 wide, to the branch `tmp/bay-look-pictures`, folder `tmp/bay-look/lights`, named `hero-sun.jpg`,
`hero-sun-level1.jpg` and so on. Then a short report with the numbers. No need to describe each picture.
