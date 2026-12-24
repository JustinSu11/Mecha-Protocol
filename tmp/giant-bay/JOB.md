# Try one bay for mechs of 33 cubes in a local copy

Rules: work only in a local copy. Never open, change, save or publish the shared place. Upload nothing. Don't touch the
checked out branch of the repo, and close only the Studio window you opened. Other threads may have windows open.

1. New temporary folder. In the repo: `git fetch origin tmp/giant-bay`, then `git archive origin/tmp/giant-bay | tar -x -C <folder>/repo`.
2. In `<folder>/repo`: `~/.rokit/bin/rojo.exe build -o ../code.rbxl`.
3. Base map: the newest local `.rbxl` copy of the whole game on this PC that other test sessions used (it needs
   `Workspace.SoloYard.HangarRing.Docks.Dock22`). Copy it to `<folder>/map.rbxl` and never edit the original.
4. `lune run repo/tmp/giant-bay/place.luau map.rbxl code.rbxl repo bay.rbxl`, and the same with `load.rbxl load` at the end.
5. Open `bay.rbxl` in a second Studio window (Studio MCP `open_place` with `file_path`).
6. Edit session, `execute_luau`: `return require(game.ReplicatedStorage.BayTrial.setup)()`. Keep the whole answer.
7. Start Play. The test runs by itself and prints lines that start with BAYTEST, up to `BAYTEST RESULT done` (about 4 minutes).
   Keep all of these lines, and every red error.
8. Pictures, in Play, after RESULT. In the Client: `game.Players.LocalPlayer.PlayerGui:SetAttribute("BayView", n)` shows view n
   from 1 to 7 without the interface, and `nil` gives the player's own view back. In the Server:
   `workspace:SetAttribute("BayMech", "giant")` changes the mech ("small", "giant", "lopsided"). Wait 5 seconds after each change.
   Take all 7 views with "small", all 7 with "giant", and views 1 and 2 with "lopsided". Also one picture of the player's own
   view at the rig with the giant mech.
   Name them such as `giant-1.png`. Look at each one: is anything missing, floating, black or cut off?
9. The player's own drive, with "giant": press E at the rig (Pilot), hold W for 20 seconds and take a picture halfway and at the
   end. Then wait up to 90 seconds for the match: does the door close behind the mech in four leaves without a gap, does the
   platform go down, and does the mech come up in the arena? Take a picture of the closed door from inside the airlock. The arena is
   still the old one, so a mech that hangs in something there is only worth a line.
10. Stop Play, `save_place`, `close_place`.

Don't run `load.rbxl` yet: measuring speed waits for its turn.
