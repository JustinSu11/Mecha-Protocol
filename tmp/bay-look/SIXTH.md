# Look at the uploaded pieces in the first halls of the wider ring

Rules: only a local copy in a Studio window of its own, no Play, upload nothing, never open, save or publish the shared place, close only
your own window, pictures through the Studio tools and never of the whole screen. This checks that the ten uploaded pictures and the 62
uploaded meshes look like the ones made in memory before. The other 45 meshes still come from memory.

1. A fresh folder. `git fetch origin tmp/bay-look`, `git archive origin/tmp/bay-look | tar -x -C <folder>/repo`. The rest runs in
   `<folder>/repo`.
2. `~/.rokit/bin/rojo.exe build -o ../code.rbxl`
3. `map.rbxl` as in the earlier looks, from before any change to the hangar. Then
   `lune run tmp/giant-ring/place.luau ../map.rbxl ../code.rbxl ../new.rbxl new` and
   `lune run tmp/bay-look/add.luau ../new.rbxl ../look.rbxl`
4. Open `look.rbxl` in your own window. `execute_luau`: `return require(game.ServerStorage.BayLook.look)()`. Keep the whole answer, both
   parts of it, and every red line of the output. If it runs too long for the tool, start it with `task.spawn` and print the answer.
5. Wait until the pictures have loaded (`game:GetService("ContentProvider").RequestQueueSize` stays 0 for 10 s). Highest quality level, light
   `day`: `return require(game.ServerStorage.BayLook.scene)("gunner")`, then a picture of each view with
   `return require(game.ServerStorage.BayLook.view)("<name>", "day")`, 5 seconds after the call:
   `final`, `trim`, `desk`, `own`, `number`, `way`, `ending`, `corner`, `hall`, `high`.
   `scene("gunner", 1)`, then `back` with the door closed. `scene("gunner", 0)` opens it.
6. Answer for the pictures, briefly:
   - `final` against `fifth/final.jpg` of this morning: same colors? Accents on the walls orange, machines yellow, the rest white and gray,
     nothing with a tint all over, nothing pink, black or without its picture. This is the main question.
   - `trim`, close to a wall: is the lettering on the plates sharp or blurry? Do edges look blocky, as from a picture that was made smaller?
   - Do the displays and lamps glow as before?
   - `number`: does the bay's number fill about three quarters of the board's height?
   - `own`: does the pilot on the lift see themselves and the mech, with no post or plate in front?
   - `ending`, `corner`, `hall`: the wall where the hall ends. Any gap, anything floating, any piece that cuts through another?
   - `back`: has the closed door a real back, seen from the airlock?
7. `way` once more at quality level 1: is the lintel with PRACTICE there now?
8. `Stats.SceneTriangleCount` and `Stats.SceneDrawcallCount` in `hall` and `high`.
9. Close your window without saving.

Pictures as JPEG, 1600 wide, to the branch `tmp/bay-look-pictures`, folder `tmp/bay-look/sixth`. Push after `own` and at the end. Text answers in
`tmp/bay-look/sixth/output.txt` too.
