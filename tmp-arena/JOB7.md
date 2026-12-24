# Seventh step of the new arena: repaired wrecks, rocks on the ground, and the pictures Justin gets

About 25 minutes. Start once JOB6 is done or stuck. These are the pictures Justin was promised, so they have to look good.

**Rules.** The same as in JOB3.md: never the shared place, never publish, no screen recording, no uploads, no FPS measuring. One Studio window of your own.

1. Stop Play, save the window's file (`new-arena-play-6.rbxl`), close it.
2. Fetch `tmp/new-arena`. In `tmp-arena/`: `lune run repack.luau <new-arena-play-6.rbxl> <new-arena-test-7.rbxl>`. Open the new file in a new window, highest graphics quality.
3. In Edit, one after the other, keep what they print:
   - `require(game.ServerStorage.NewArena.Ground).write(workspace.SoloYard)` in a `task.spawn` (about 4 minutes). It writes the ground again: the wheel tracks should have no pale spots now.
   - `require(game.ServerStorage.NewArena.Ground).marks(workspace.SoloYard)`
   - `local wrecks = require(game.ServerStorage.NewArena.Make)() print(wrecks.kit(), wrecks.landmarks(workspace.SoloYard))`, then `local look = require(game.ServerStorage.NewArena.Look) look.roll(workspace.SoloYard) look.count(workspace.SoloYard) look.light()`
4. **Do the rocks lie on the ground now?** The same check as last time for every boulder: the gap between its lowest point and the ground under it. It should be zero or less for all of them.
5. Pictures in Edit with `look.at(name)`: `"over"`, `"giant"`, `"road"`, `"low"`, `"flats"`, and the sites `1`, `2`, `6`, `7`, `8`, `9`. Compare them with the fifth try: are the tank stairs whole, does the cooling tower's inside still show a grid of rust spots, does the giant's spine lie on its beam, are the window posts of the tower block held at both ends, are there no white letters on white containers?
6. Save the file. Then Play: with the attribute `ArenaSkip` on Workspace only the fight runs. As soon as the bots are out (`ARENATEST fight 10 s`), take the pictures **with mechs in them**: `workspace:SetAttribute("ArenaView", "Bot<number>")` on the server follows a bot. Look for at least six good ones: a mech with a wreck behind it, a mech on a road between cliffs, two mechs that fight, a mech under the giant. 1600 wide. If the followed mech covers the picture, or the legs don't move, say so.
7. Push everything to `tmp-arena/shots-7/`, tell me which three you would show Justin first, and say plainly what is still wrong. Keep the window open.
