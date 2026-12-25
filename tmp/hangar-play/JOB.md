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

## Second look, with the fixes

The colors, the lettering, the lamps and the bay numbers changed, and there is terrain right under the floor now. Folder
`tmp/hangar-play/second`. Skip the parts above, and do this:

1. Close the old window without saving. Build a new place as in steps 1 to 3, from the newest `tmp/hangar-play` and the newest
   `tmp/bay-upload`. Then step 4.
2. Edit, highest quality level: `own`, `hall`, `out`, `gate`, `outside`, `across`, `targets`, `stage`, `screen`.
   Is the orange the same inside and outside of the gate? Do the cranes and arms look amber, not lemon or brown? Can you read the
   hanging number of a bay from `gate`? Does the terrain show through the floor anywhere?
3. Quality level 1 and level 3: `outside`, `across`, `stage`, `own`. Is the terrain drawn to the horizon at level 1?
4. Play, highest level, wait for `PLAYTEST DONE`. Then `PlayView` = `out`, `stage`, `strip`, and `screen` three times, 4 seconds apart. Watch
   `screen` for 40 seconds: does the mech turn smoothly, does it stay inside the picture, does the next one fade in?
5. In Play at level 1: `out` and `stage`.
6. Stop Play, close your window without saving, push, report.

## Third look: everything uploaded, built by the package for the shared place (about 40 minutes)

This is also the rehearsal of `tmp-hangar-place/JOB.md`, which later runs in the shared place. Only the local copy, nothing uploaded, nothing
published. No other window may measure frame rates meanwhile. Pictures to the branch `tmp/hangar-play-pictures`, folder `tmp/hangar-play/third`, all
lines in `output.txt`.

1. A fresh folder with the newest `tmp/hangar-play`, as in steps 1 and 2 at the top but **without** the fourth file, and `tmp-hangar-place` from
   the newest `tmp/hangar-place`. Put its `HangarPlace.rbxmx` into the Plugins folder, then open `play.rbxl`.
2. Edit: `return require(game.ReplicatedStorage.HangarPlay.setup)(true)`. It only takes the old arena away.
3. `workspace:SetAttribute("MechaHangar", "build")`. Wait for the line with `HANGAR OK` or `HANGAR WRONG`, and write down the seconds. Then `undo`,
   then `build` again, then `check`, then `done`, each with its line. Every one has to say OK. If one says WRONG, push its lines and tell me.
   Take the plugin out of the folder afterwards.
4. `return require(game.ReplicatedStorage.HangarPlay.edit).mechs()`.
5. Highest quality level: `own`, `hall`, `out`, `gate`, `outside`, `tall`, `across`, `targets`, `stage`, `screen`. In `tall`, does the biggest mech touch
   the gate anywhere?
6. Quality level 1 and level 3: `outside`, `across`, `stage`, `own`, `high`. At level 1 the far side of the yard and the stage now come from the
   backdrop. Is there a hole, a doubled edge or a color that doesn't fit? Compare each with the same view at the highest level.
7. Play, highest level, hands off until `PLAYTEST DONE`. Keep every `PLAYTEST` line and every red line. The lines `Fight` and `End` have to show
   five squads with their scores, LIVE and then FINAL, and nothing cut off.
8. In Play, `workspace:SetAttribute("PlayFight", "Fight")` on the client, then `PlayView` = `screen`, `strip` and `stage`. The same with `End`. Compare
   with `docs/screens/yard/scores.jpg`. Then `PlayFight` = nil, and `screen` once more.
9. In Play at level 1 and level 3: `out`, `stage`, `outside`.
10. `PlayView` = `free`. Walk to the lift, ride it up and down, plug in, drive out through the gate. The arms at the sides come up to the mech. Stop
    Play, close your window without saving, push, report.
