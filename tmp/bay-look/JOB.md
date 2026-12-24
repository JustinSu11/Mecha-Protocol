# See the new look of one hangar bay in a local copy

What it is for: Justin asked for a hangar that looks AAA. The pieces are modeled, and this shows how they look in Roblox's own light.

Rules: work only in a local copy. Never open, change, save or publish the shared place. Upload nothing. Don't touch the
checked out branch or any original file, and close only the Studio window you opened. Other sessions have Studio windows open now:
one of them tests the same bay. Take pictures only of your own Studio window through the Studio tools, never of the whole screen.

1. New temporary folder. In the repo: `git fetch origin tmp/bay-look`, then `git archive origin/tmp/bay-look | tar -x -C <folder>/repo`.
   Everything below runs in `<folder>/repo`. It also holds `tmp/giant-bay`, the test of the bay's shape that this one builds on.
2. `~/.rokit/bin/rojo.exe build -o ../code.rbxl`
3. Base map: the newest local `.rbxl` copy of the whole game that other test sessions used (it needs
   `Workspace.SoloYard.HangarRing.Docks.Dock22`). Copy it to `<folder>/map.rbxl`.
4. `lune run tmp/giant-bay/place.luau ../map.rbxl ../code.rbxl . ../bay.rbxl`, then
   `lune run tmp/bay-look/add.luau ../bay.rbxl ../look.rbxl`
5. Open `look.rbxl` in a Studio window of its own (Studio MCP `open_place` with `file_path`). Stay in Edit: don't press Play.
6. `execute_luau`: `return require(game.ReplicatedStorage.BayTrial.setup)()`. Keep the answer.
7. `execute_luau`: `return require(game.ServerStorage.BayLook.look)()`. Keep the answer. If it fails on one call, such as a
   property that Roblox refuses, fix that line in the ModuleScript in your window, say what you changed, and run it again.
8. For each of hero, front, door, high, side, roof, wall, floor: `execute_luau` with
   `return require(game.ServerStorage.BayLook.view)("hero")`, wait 5 seconds, and take a picture of the viewport. Use the highest
   quality level in Studio's rendering settings if the tools let you, and say which level it was.
9. Look at each picture next to the render, `<repo>/docs/maps/hangar-look.jpg` for hero. Answer for each one: is anything
   missing, black, inside out, flickering, floating, blurry or stretched? Are the lamps bright? Are the words readable? Do the
   soft shadows at the foot of the walls look soft, or like hard dark boxes?
10. Hide the new look and take `hero` again, so we can compare: `workspace.SoloYard.HangarRing.Look22.Parent = game.ServerStorage`,
    then put it back.
11. Then say `workspace.CurrentCamera` view `hero` once more with the lowest quality level (1), which is what a weak phone shows.
12. Close your window without saving.

Commit the pictures as JPEG, at most 1600 pixels wide, to a new branch `tmp/bay-look-pictures` from a separate worktree in your
temporary folder, and push it. No pull request. Name them `hero.jpg`, `hero-low.jpg`, `hero-plain.jpg` and so on.
