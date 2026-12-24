# Ride the lift once more, with its real model and the new look of the hangar

Rules: work only in a local copy. Never open, change, save or publish the shared place. Upload nothing. Don't touch the
checked out branch of the repo, and close only the Studio window you opened. Other threads may have windows open. Don't
measure frame rates.

1. New temporary folder. In the repo: `git fetch origin tmp/giant-bay-lift`, then
   `git archive origin/tmp/giant-bay-lift | tar -x -C <folder>/repo`.
2. In `<folder>/repo`: `~/.rokit/bin/rojo.exe build -o ../code.rbxl`.
3. Base map: the same `map.rbxl` as in the last run (`scratchpad\pr1181\map.rbxl` of session 474710168384). If it is gone, take
   the newest local `.rbxl` copy of the whole game that has `Workspace.SoloYard.HangarRing.Docks.Dock22`. Work on a copy.
4. Still in `<folder>/repo`: `lune run tmp/giant-bay/place.luau ../map.rbxl ../code.rbxl . ../bay.rbxl`, then
   `lune run tmp/bay-look/add.luau ../bay.rbxl ../look.rbxl`.
5. Open `look.rbxl` in a Studio window of its own (Studio MCP `open_place` with `file_path`).
6. Edit session, `execute_luau`, one after the other, and keep both answers. The first one makes all meshes and may take a few minutes:
   `return require(game.ReplicatedStorage.BayTrial.setup)()` and `return require(game.ReplicatedStorage.BayLook.look)()`.
7. Start Play and watch the output. The player's side makes the meshes again, so give it a few minutes until
   `pieces of the bay have their mesh`. A line `no pictures on this side` is fine: then the pieces are plain. The test then runs by
   itself and prints lines that start with BAYTEST. It stops for you twice in the first ride and once in each other one:
   - `PRESS E now, for real`: send one real press of the E key to the game window (not from a script).
   - `PICTURE small-up` (then `giant-up`, `lopsided-up`): the pilot is on the platform at the mech's head. Take three pictures:
     the player's own view (`small-up-own.png`), and after `game.Players.LocalPlayer.PlayerGui:SetAttribute("BayView", n)` in
     the Client views 1 and 4 (`small-up-1.png`, `small-up-4.png`). For `lopsided` also view 3. Then set BayView back to `nil`, and
     set the attribute `BayGo` of the same PlayerGui to true. The test waits up to 3 minutes for you.
   Keep every BAYTEST line up to `BAYTEST RESULT done`, and every red error.
8. The door, after RESULT: in the Server `workspace:SetAttribute("BayDoor", 1)`, then views 2, 5 and 8 in the Client (`door-2.png`,
   `door-5.png`, `door-8.png`). Any light between the leaves, or a dark slot over the top one? Then `BayDoor` back to 0 and view 5
   once more (`door-open-5.png`): does anything of the door still hang in the doorway?
9. The biggest mech, driven by the player: in the Server `workspace:SetAttribute("BayMech", "giant")`, wait 5 seconds, press E at the
   rig (Pilot), wait 3 seconds, and take a picture of the player's own view (`giant-drive-1.png`). Hold W for 20 seconds and take
   another one halfway and at the end (`giant-drive-2.png`, `giant-drive-3.png`). Does anything stand between the camera and the mech,
   such as the dock's columns or the number sign? Keep the BAYTEST CAMERA lines. Then the same with "small" and one picture
   (`small-drive.png`): here roof, columns and number must stay.
10. Look at every picture yourself: is anything missing, floating, black or cut off? Does the lift's arm or platform go through the
    mech? Can the pilot see over the railing?
11. Stop Play, `save_place`, `close_place`.
12. Pictures as `.png` and all kept lines as `output.txt` into `tmp/giant-bay/pictures-3` on a new branch `tmp/giant-bay-lift-pictures-3`
    (from origin/tmp/giant-bay-lift, through a worktree of your own), push it, and answer with what passed, what failed and what you
    saw in the pictures. No pull request.
