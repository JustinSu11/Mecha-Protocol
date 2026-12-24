# Sixth step of the new arena: driving, a fight of 32 bots, and what a player sees

About 25 minutes, in Play, in your own window. Meanwhile I fix the wrecks, so this uses the arena of the fifth try.

**Rules.** The same as in JOB3.md: never the shared place, never publish, no screen recording, no uploads, no FPS measuring. One Studio window of your own. If a script fails, fix that line in your copy, say what you changed, and go on. Send me what you have after step 4 and after step 6 without waiting for an answer.

1. Check that `new-arena-test-5.rbxl` is saved, then close its window.
2. Fetch the branches `tmp/new-arena` (folder `tmp-arena/`) and `tmp/new-arena-code`. Unpack `tmp/new-arena-code` into a new folder and build it: `rojo build -o <code.rbxl>`.
3. In `tmp-arena/`: `lune run replay.luau <new-arena-test-5.rbxl> <code.rbxl> <new-arena-play-6.rbxl>`. It puts in the new game code (all mechs 2.5 times faster, bots that plan their way) and the test, switches the game's own scripts off and keeps the wrecks loaded for every player. It prints how many wrecks that are.
4. Open the new file in a new window and start Play. The test runs by itself and prints lines that start with `ARENATEST`, up to `ARENATEST RESULT done` (about 7 minutes): mechs far from the middle of the world, small and huge mechs driving to all lift places and wrecks, and a fight of 32 bots. Keep all of these lines and every red error.
5. If something goes wrong that makes the rest worthless (all mechs stuck, all bots standing still, the same red error over and over), stop, look for the cause and tell me.
6. After RESULT the bots fight on. Pictures of Play with the connector's `screen_capture`, 1600 wide, highest graphics quality. On the server: `workspace:SetAttribute("ArenaView", "over")`, wait 10 seconds, take the picture. The same for `"low"`, `"air"`, `"flats"`, `"giant"`, `2`, `5`, `9`, and `"Bot1"`, `"Bot4"`, `"Bot7"` (the camera follows that bot; if it stands badly, take another number). Save them to `tmp-arena/shots-6/` and push them.
7. The question behind the pictures: **how far does a player see the ground and the wrecks?** Compare `over`, `air` and `giant` with the ones of the fifth try, which were taken in Edit where everything is loaded. Is far ground missing, flat, or torn? From about how many studs on? Write down `Workspace.StreamingTargetRadius` and `StreamingMinRadius` too, and the line `ARENATEST the player's side has ... meshes`.
8. If far ground is missing: stop Play, set `Workspace.StreamingTargetRadius` to 9000 in Edit, Play again with the same views `over` and `air` (you can skip the tests: views work five seconds after the start only once the tests are over, so set `ViewFrom`, `ViewAt` and `ViewWide` on Workspace by hand to the values they had). Write down the memory of the player's side (`Stats:GetTotalMemoryUsageMb()` on the client) with both numbers.
9. `workspace:SetAttribute("ArenaStop", true)`, stop Play, keep the window open and wait.
