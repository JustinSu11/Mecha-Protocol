# Why the shield isn't drawn far away at a low graphics level (10 minutes, in Edit, no Play)

At level 1 the new bubble showed at 80 and 180 studs, but not at 300. This finds out which kinds of ball still show.

1. In Edit in your own window with `shield-test-3.rbxl` (never the shared place). No upload, no save, no Play, so it can run beside another window that plays.
2. Note the graphics level for Edit. For each level `1`, `2`, `3` and `5`: set it, then for each distance `220`, `300`, `450`, `900`: `workspace:SetAttribute("FarAt", distance)`, run `shield-studio/FarStage.luau`, wait 4 seconds, take one still named `far-level<level>-<distance>.jpg`. Ten kinds stand in two rows, each with its name above it.
3. Write a table into `shield-studio/result-far/table.md`: for each level and distance, the numbers of the kinds that show.
4. One more at level 1 and `300`: move the camera so that kind 1 is 220 studs away and look if it comes back. If a kind only shows once you are closer, say at which distance, to 25 studs.
5. Put the graphics level back. Delete `FarStage`. Stills (JPG, each under 900 KB) into `shield-studio/result-far/`, push only `tmp/shield-studio`, report in a few lines.
