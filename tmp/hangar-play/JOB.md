# Look at the new hangar, its yard and the big screens in Play

Rules: only a local copy in a Studio window of its own, upload nothing, never open, save or publish the shared place. Close only
your own window. Pictures through the Studio tools and never of the whole screen. No frame rates here, so it doesn't need the
measuring turn. Drive C needs at least 20 GB free, and at most four other Studio windows may be open. Otherwise stop and say so.

This only works once `models/assets.json` has the IDs of the second upload (`BayRoof1` and `YardGround.Color` are in it).

1. A fresh folder. `git fetch origin tmp/hangar-play`, `git archive origin/tmp/hangar-play | tar -x -C <folder>/repo`. The rest
   runs in `<folder>/repo`. `~/.rokit/bin/rojo.exe build -o ../code.rbxl`
2. `map.rbxl` as in the earlier looks, from before any change to the hangar. Then
   `lune run tmp/hangar-play/place.luau ../map.rbxl ../code.rbxl ../play.rbxl`
3. Open `play.rbxl` in your own window. `execute_luau` in Edit: `return require(game.ReplicatedStorage.HangarPlay.setup)()`. Keep the
   whole answer. If it runs too long for the tool, start it with `task.spawn` and print the answer. A line `STILL THERE` is something
   of the old map that stands in the way.
4. One picture in Edit, straight down on the whole ring from 9,000 studs up.
5. Highest quality level, then Play. Don't touch the mouse or keys until `PLAYTEST DONE` (about 2 minutes). Keep every `PLAYTEST`
   line and every red line. The old arena has no ground in this copy, so ignore errors about lifts or matches, but keep them.
6. Pictures in Play: set `workspace:SetAttribute("PlayView", "<name>")` on the client, wait 5 seconds, take the picture. Names: `own`,
   `lift`, `hall`, `out`, `gate`, `outside`, `fronts`, `targets`, `across`, `high`, `stage`, `screen`, `strip`. Then `own`, `outside`,
   `across` and `stage` again at quality level 1, and at level 3.
7. Look at the ground and the painted lines while the camera moves: `PlayView` = `free` gives it back. Does anything flicker? Does
   the mech on the screen turn smoothly, and does the next one fade in?
8. Compare `gate`, `stage` and `across` with `docs/maps/yard-look.jpg`, and `screen` with `docs/screens/yard/mechs.jpg`. Say what
   differs: missing pieces, wrong colors, sky between pieces, black or blown-out surfaces, text that is cut off or unreadable.
9. Stop Play, close your window without saving.

Pictures as JPEG, 1600 wide, to the branch `tmp/hangar-play-pictures`, folder `tmp/hangar-play/result`, with all lines in
`output.txt`. No pull request.
