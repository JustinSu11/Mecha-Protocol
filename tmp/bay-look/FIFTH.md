# Look at the whole new hangar, all 32 bays

Rules: only a local copy in a Studio window of its own, no Play, upload nothing, never open, save or publish the shared place, close only
your own window, pictures through the Studio tools and never of the whole screen. Justin approved the look of one bay today; this checks
the last fixes and all 32 bays before the pieces get uploaded.

1. A fresh folder. `git fetch origin tmp/bay-look`, `git archive origin/tmp/bay-look | tar -x -C <folder>/repo`. The rest runs in
   `<folder>/repo`.
2. `~/.rokit/bin/rojo.exe build -o ../code.rbxl`
3. `map.rbxl` as in the earlier looks, from before any change to the hangar. Then
   `lune run tmp/giant-ring/place.luau ../map.rbxl ../code.rbxl ../new.rbxl new` and
   `lune run tmp/bay-look/add.luau ../new.rbxl ../look.rbxl`
4. Open `look.rbxl` in your own window. `execute_luau`: `return require(game.ServerStorage.BayLook.look)()`. It builds everything in one go
   and can take a few minutes; if the tool gives up waiting, start it with `task.spawn` and print the answer. Keep the whole answer and
   every red line of the output. If Roblox refuses a line, such as `AlphaMode`, `EmissiveMaskContent` or `AddTag`, fix that one line in the
   ModuleScript in your window, go on, and tell me the line.
5. Highest quality level, light `day`: `return require(game.ServerStorage.BayLook.scene)("gunner")`, then a picture of each view with
   `return require(game.ServerStorage.BayLook.view)("<name>", "day")`, 5 seconds after the call:
   `final`, `front`, `number`, `desk`, `way`, `inside`, `left`, `hall`, `between`, `ring`, `high`.
   `scene("gunner", 1)`, then `airlock` with the door closed. `scene("gunner", 0)` opens it.
6. Answer for the pictures, briefly:
   - Colors: are the accents on the walls orange, the machines yellow and everything else white and gray? A new way of coloring is used
     (`AlphaMode = TintMask`), so say if anything has a tint all over, or none at all.
   - `number`: does the bay's number fill about three quarters of the board's height, and is it in the middle?
   - `way` and `left`: the doorway PRACTICE between bays 20 and 21. Is there any gap to the sky, a wall that ends in the air, a piece that
     stands in the opening, or a pier in front of it? With rays along the way in, from (-160 to 200, 5 to 345) counted from the line
     between the two bays: is all of it free?
   - `ring`: does every bay look finished, or does one miss its roof, walls or dock? Any part of the old hangar left?
   - `airlock`: are the short lamps beside the door lit over their whole length?
   - Anything black, stretched, floating, flickering or cut off.
7. `final` and `way` once more at quality level 1.
8. The memory that Studio uses with this place open, and `Stats.SceneTriangleCount` and `Stats.SceneDrawcallCount` in the views `hall` and
   `high`, if the tools give them.
9. Close your window without saving.

Pictures as JPEG, 1600 wide, to the branch `tmp/bay-look-pictures`, folder `tmp/bay-look/fifth`. Push after `way` and at the end. Text answers
in `tmp/bay-look/fifth/output.txt` too.
