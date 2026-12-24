# Haze job: how far a mech reads through the skies' haze

Edit only. No Play, nothing saved to Roblox, nothing published, no upload, never the shared place.

1. Open `haze/haze.rbxl` from this branch in its own Studio window. It is empty apart from the two modules.
2. `require(game.ReplicatedStorage.Haze).build()`, once.
3. For each line below: `Haze.shot(sky, density)`, then `screen_capture`, and save the picture as `haze/out/<sky>-<density>.png`.
   - Clear: nil, 0.12, 0.08, 0.05, 0.03, 0
   - GoldenMorning: nil, 0.16, 0.12, 0.08, 0.05, 0
   - Cloudy: nil
4. In each picture, take the average color of a 5 by 5 pixel square at each point that `shot` returned. The points are shares of
   the 3D view. If the picture shows more than the view, or less, find the boards by eye once and correct for it.
5. Write `haze/out/haze.csv`: sky, density, distance, black R G B, white R G B. Then the share of contrast that is left: the
   brightness (0.2126 R + 0.7152 G + 0.0722 B) of white minus black, divided by the same at 100 studs in the same picture.
6. Commit the pictures and the table to this branch and push it. Close your window without saving.

Look at one picture yourself first: six boards side by side, each half black and half white. If a board is missing or the
boards at 6,400 and 16,000 studs are cut off, say so instead of measuring something else.
