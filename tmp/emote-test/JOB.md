# Studio job: the two-player emote test

Everything happens in a LOCAL copy, in a second Studio window. Never save, publish or change the shared place, never restore a version, and never use "Download a Copy". Change no code of the game and no branch that is checked out.

1. New temporary folder. `git fetch origin dev tmp/emote-test`. Take `src`, `default.project.json` and `rokit.toml` with `git archive origin/dev`, and the folder `tmp/emote-test` with `git archive origin/tmp/emote-test`. Write down the dev commit. It must contain the squad sign fix: `src/client/SquadSigns.luau` has `AlwaysOnTop`.
2. There: `~/.rokit/bin/rojo.exe build -o code.rbxl`.
3. Base map: `C:\Users\justi\AppData\Local\Temp\claude\s\362261830067\scratchpad\dock-test3.rbxl`. Copy it, never edit it. If it is gone, look for the copy that a later test left in a temp folder, and say which one you used.
4. `lune run place.luau <copy of the map> code.rbxl emote-test-place.rbxl`.
5. Start a second Studio window from PowerShell and open the file with the Studio MCP's `open_place` (`file_path`).
6. In the edit session run `check.luau` with `execute_luau`. It has to say "ready". Then run `run.luau`. A server and two client windows open.
7. Read the output until `EMOTETEST RESULT`, up to 8 minutes. After each `EMOTESHOT` line the windows stand still for 4 seconds: take a `screen_capture` of player 1's window for `own sign` and `own sign, close camera`, and of player 2's window for the two `player 2 sees the sign` ones. These four matter most. Also take player 2's window at `ride`. Player 1 is the pilot with the sign.
8. If it stops before the end, run it once more. Don't fix the game or the test. Report what it said.
9. Then: set the size of the client window to about 705 by 338 with the device emulator or by making the window smaller, run it again, and take the same pictures. Skip this if it takes longer than 5 minutes.
10. Check that `ServerScriptService.EmoteTest` and `StarterPlayer.StarterPlayerScripts.EmoteTest` are gone. `save_place` (this saves the local file), then `close_place`. Close only this window.

Report every EMOTETEST line word for word, the dev commit, the window sizes, new errors from the game's own scripts, and what each picture shows: is the whole sign readable, and does anything cover it? Push the pictures as JPGs to a branch you may push to, in `tmp/emote-test/shots`, from a separate clone or worktree, and say which branch. The checked out branch stays as it is.
