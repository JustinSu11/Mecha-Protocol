# Play the new hangar with its light and all uploaded pieces

Rules: only a local copy in a Studio window of its own, upload nothing, never open, save or publish the shared place, close only your own
window, pictures through the Studio tools and never of the whole screen. No frame rates here, so it doesn't need the measuring turn.

1. A fresh folder. `git fetch origin tmp/bay-look`, `git archive origin/tmp/bay-look | tar -x -C <folder>/repo`. The rest runs in
   `<folder>/repo`. `~/.rokit/bin/rojo.exe build -o ../code.rbxl`
2. `map.rbxl` as in the earlier looks, from before any change to the hangar. Then
   `lune run tmp/giant-ring/place.luau ../map.rbxl ../code.rbxl ../new.rbxl new` and
   `lune run tmp/bay-look/play/place.luau ../new.rbxl ../play.rbxl`
3. Open `play.rbxl` in your own window. `execute_luau` in Edit: `return require(game.ServerStorage.LightTest)()`. Keep the whole answer. If it
   runs too long for the tool, start it with `task.spawn` and print the answer. All 27 new meshes come from their uploads now.
4. Highest quality level, then Play. Don't touch the mouse or keys until `LIGHTTEST DONE` (about 2 minutes). Keep every `LIGHTTEST` line and
   every red line.
5. Pictures in Play: set `workspace:SetAttribute("LightView", "<name>")`, wait 5 seconds, take the picture. Names: `own`, `launch`, `out`,
   `outside`, `across`, `hall`, `lift`. Then the same at quality level 1 for `own`, `out` and `outside`.
6. `LightView` = `free` gives the camera back. Open build mode the way a player does, take a picture, close it, and take `own` again. Is the light
   the same as before?
7. Answer briefly: does anything look wrong or different from the look in Edit (pieces missing, wrong colors, sky between pieces, black or
   blown-out surfaces)? In `out` and `outside`: can you read what is in the bay from outside, and the yard from inside?
8. Stop Play, close your window without saving.

Pictures as JPEG, 1600 wide, to the branch `tmp/bay-look-pictures`, folder `tmp/bay-look/eighth`, with all lines in `output.txt`.
