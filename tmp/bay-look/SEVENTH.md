# Look at the hangar as one ring, before the last pieces get uploaded

Rules: only a local copy in a Studio window of its own, no Play, upload nothing, never open, save or publish the shared place, close only
your own window, pictures through the Studio tools and never of the whole screen. 27 meshes come from memory, the rest is uploaded.

1. A fresh folder. `git fetch origin tmp/bay-look`, `git archive origin/tmp/bay-look | tar -x -C <folder>/repo`. The rest runs in
   `<folder>/repo`. `~/.rokit/bin/rojo.exe build -o ../code.rbxl`
2. `map.rbxl` as in the earlier looks, from before any change to the hangar. Then
   `lune run tmp/giant-ring/place.luau ../map.rbxl ../code.rbxl ../new.rbxl new` and
   `lune run tmp/bay-look/add.luau ../new.rbxl ../look.rbxl`
3. Open `look.rbxl` in your own window. `execute_luau`: `return require(game.ServerStorage.BayLook.look)()`. Keep the whole answer and every red
   line. If it runs too long for the tool, start it with `task.spawn` and print the answer.
4. Wait until the pictures have loaded. Highest quality level, light `day`: `return require(game.ServerStorage.BayLook.scene)("gunner")`, then a
   picture of each view with `return require(game.ServerStorage.BayLook.view)("<name>", "day")`, 5 seconds after the call:
   `final`, `own`, `launch`, `launch2`, `seam`, `hall`, `high`, `yard`, `ring`. Then `scene("gunner", 1)` and `back`, and `scene("gunner", 0)`.
5. Answer briefly:
   - Any gap, anything floating, any piece that cuts through another, any flicker when the camera moves a little? Look most at `launch`
     (plates on the platform that goes down), `seam` and `hall`.
   - `own`: is the top of the picture free now?
   - Is any lettering mirrored or upside down on the plinths of the walls?
   Behind bay 22 a plain way into an old practice arena still cuts through the wall between 22 and 23. That goes away and doesn't count.
6. Quality level 1: `final` and `launch2`. Does any sky show between the pieces of the walls or the roof?
7. A cheaper way to draw, for phones. In `hall` and `high` at the highest level, note `Stats.SceneTriangleCount` and
   `Stats.SceneDrawcallCount`. Then set `RenderFidelity` to `Automatic` on every MeshPart in `SoloYard.HangarRing` that has a MeshId (try it with
   `execute_luau`, in a `pcall`), wait 10 s, note both numbers again and take `hall`, `high` and `final` once more as `hall-auto` and so on. Is a
   difference visible in the pictures, such as holes, melted edges or blurry pictures? If Roblox doesn't allow the change, say so and
   skip this.
8. Close your window without saving.

Pictures as JPEG, 1600 wide, to the branch `tmp/bay-look-pictures`, folder `tmp/bay-look/seventh`, with the text answers in `output.txt`. Push
after step 5 and at the end.
