# Try the lift of the big dock in a local copy

Rules: work only in a local copy. Never open, change, save or publish the shared place. Upload nothing. Don't touch the
checked out branch of the repo, and close only the Studio window you opened. Other threads may have windows open.

1. New temporary folder. In the repo: `git fetch origin tmp/giant-bay-lift`, then
   `git archive origin/tmp/giant-bay-lift | tar -x -C <folder>/repo`.
2. In `<folder>/repo`: `~/.rokit/bin/rojo.exe build -o ../code.rbxl`.
3. Base map: `C:\Users\justi\AppData\Local\Temp\claude\s\474710168384\scratchpad\pr1181\map.rbxl`. If it is gone, take
   the newest local `.rbxl` copy of the whole game that other test sessions used (it needs
   `Workspace.SoloYard.HangarRing.Docks.Dock22`). Copy it to `<folder>/map.rbxl` and never edit the original.
4. `lune run repo/tmp/giant-bay/place.luau map.rbxl code.rbxl repo bay.rbxl`.
5. Open `bay.rbxl` in a second Studio window (Studio MCP `open_place` with `file_path`).
6. Edit session, `execute_luau`: `return require(game.ReplicatedStorage.BayTrial.setup)()`. Keep the whole answer.
7. Start Play and watch the output. The test runs by itself and prints lines that start with BAYTEST. It stops for you twice:
   - `PRESS E now, for real`: send one real press of the E key to the game window (not from a script).
   - `PICTURE small-up` (then `giant-up`, `lopsided-up`): the pilot is on the platform at the mech's head. Take three pictures:
     the player's own view (`small-up-own.png`), and after `game.Players.LocalPlayer.PlayerGui:SetAttribute("BayView", n)` in
     the Client views 1 and 4 (`small-up-1.png`, `small-up-4.png`). Then set BayView back to `nil`, and set the attribute
     `BayGo` of the same PlayerGui to true. The test waits up to 3 minutes for you.
   Keep every BAYTEST line up to `BAYTEST RESULT done` (about 10 minutes), and every red error.
8. The door, after RESULT: in the Server `workspace:SetAttribute("BayDoor", 1)`, then view 2 and view 5 in the Client
   (`door-2.png`, `door-5.png`). Any light between the leaves? Then `workspace:SetAttribute("BayDoor", 0)`.
9. The biggest mech, driven by the player: in the Server `workspace:SetAttribute("BayMech", "giant")`, wait 5 seconds, press E at the
   rig (Pilot), and take a picture of the player's own view (`giant-drive-1.png`). Hold W for 20 seconds and take another one
   halfway and at the end (`giant-drive-2.png`, `giant-drive-3.png`). Is the whole mech on the screen, is the roof away, and is
   anything black? Keep the BAYTEST CAMERA lines. Then the same with "small" and one picture: here the roof must stay.
10. Look at every picture yourself: is anything missing, floating, black or cut off? The lift is made of plain bars on purpose, if
    setup says so.
11. Stop Play, `save_place`, `close_place`.
