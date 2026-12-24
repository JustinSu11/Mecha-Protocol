# Look at the new hangar, its yard and the big screens, first in Edit and then in Play

Rules: only a local copy in a Studio window of its own, upload nothing, never open, save or publish the shared place. Close only
your own window. Pictures through the Studio tools and never of the whole screen. No frame rates here, so it doesn't need the
measuring turn. Drive C needs at least 20 GB free, and at most four other Studio windows may be open. Otherwise stop and say so.

51 meshes and 3 pictures aren't uploaded yet. This copy makes them in memory, from the package of that upload. They show in Edit. In
Play they don't reach the player's side, so there the walls, the roof and most of the yard are missing. That is expected.

## Build

1. A fresh folder. `git fetch origin tmp/hangar-play tmp/bay-upload`, `git archive origin/tmp/hangar-play | tar -x -C <folder>/repo`,
   and `git archive origin/tmp/bay-upload tmp-bay-upload/MechaBay2.rbxmx | tar -x -C <folder>`. The file is only read here, never
   put it into the Studio plugins. The rest runs in `<folder>/repo`. `~/.rokit/bin/rojo.exe build -o ../code.rbxl`
2. `map.rbxl` as in the earlier looks, from before any change to the hangar. Then
   `lune run tmp/hangar-play/place.luau ../map.rbxl ../code.rbxl ../play.rbxl ../tmp-bay-upload/MechaBay2.rbxmx`
3. Open `play.rbxl` in your own window. `execute_luau` in Edit: `return require(game.ReplicatedStorage.HangarPlay.setup)()`. Keep the
   whole answer. If it runs too long for the tool, start it with `task.spawn` and print the answer. A line `STILL THERE` is something
   of the old map that stands in the way.

## Edit: the look

4. `return require(game.ReplicatedStorage.HangarPlay.edit).mechs()`, and keep the answer.
5. Highest quality level. For each name: `return require(game.ReplicatedStorage.HangarPlay.edit).view("<name>")`, wait 5 seconds, take
   the picture. Names: `own`, `lift`, `hall`, `out`, `gate`, `outside`, `fronts`, `targets`, `across`, `high`, `stage`, `screen`, `strip`.
   The screens are dark in Edit, that is fine.
   **Push the pictures and the answers so far, and tell me.** Then go on.
6. `across`, `stage` and `gate` again with the skies: `view("across", "Cloudy")` and `view("across", "GoldenMorning")`, the same for the
   other two. Then `own`, `outside`, `across` and `stage` at quality level 1, and at level 3.
7. One picture straight down on the whole ring from 9,000 studs up.
8. Compare `gate`, `stage` and `across` with `docs/maps/yard-look.jpg`. Say what differs: missing or floating pieces, pieces that cut
   through each other, wrong colors, sky between pieces, black or blown-out surfaces, mirrored or upside-down lettering. Move the camera
   a little in `gate`, `targets` and `stage`: does anything flicker on the ground or the painted lines?

## Play: the big screens and the light

9. Highest quality level, then Play. Don't touch the mouse or keys until `PLAYTEST DONE` (about 2 minutes). Keep every `PLAYTEST`
   line and every red line. The old arena has no ground in this copy, so ignore errors about lifts or matches, but keep them.
10. Pictures in Play: set `workspace:SetAttribute("PlayView", "<name>")` on the client, wait 5 seconds, take the picture. Names: `own`,
    `out`, `stage`, `screen`, `strip`. Watch `screen` for half a minute: does the mech turn smoothly, does the next one fade in, is any
    text cut off? Compare it with `docs/screens/yard/mechs.jpg` and `strip` with `docs/screens/yard/strip.jpg`.
11. Stop Play, close your window without saving.

Pictures as JPEG, 1600 wide, to the branch `tmp/hangar-play-pictures`, folder `tmp/hangar-play/first`, with all lines in `output.txt`.
Push after step 5, after step 8 and at the end. No pull request.

## Again, once the pieces are uploaded

The same without the fourth file in step 2: then nothing is made in memory, and Play shows everything. Folder `tmp/hangar-play/second`.
