# Punch at a close mech (PR 1121)

Same rules as in `JOB.md`: only a LOCAL copy, one Studio window of yours, never the shared place, never publish, never restore a version, don't touch windows that other jobs opened, take pictures of the Studio window only. A game may be running on the PC, leave it alone.

Two worktrees: `origin/dev` (the old way) and `origin/fix/punch-close` (the fix). The same local place as in the last tests, with Shared, Server and Client of the worktree swapped in. The arm models are in the place already or in your last copy.

1. Put `tmp-guns/punch/PunchCheck.server.luau` into ServerScriptService and `PunchCheck.client.luau` as a LocalScript into StarterPlayer.StarterPlayerScripts. Workspace attributes: `MechTest = 0`, `PunchCheckCenter` (Vector3) = the flat open spot of the speed test, or another with about 300 studs free around it.
2. Play with the code of **dev**. It runs by itself for about 2 minutes, leave mouse and window alone. Copy all lines that start with PUNCHCHECK, and any red error.
3. The same with the code of **fix/punch-close**. A case with "NO punch" in its name must show 0 punches, "NO hit" 0 hits, all others at least 1 punch and 1 hit and "ticks" on the crosshair before it.
4. Pictures from the second run, as the player sees it: `punch/before.jpg` (a "low mech 20 ahead" just before the punch, with the crosshair in view) and `punch/lands.jpg` (0.3 to 0.4 seconds after a punch started: does the fist touch the mech?). Then one from the side of the same moment, `punch/side.jpg`. The Workspace attribute `PunchCase` says which case runs. You can play it again for them, or freeze the game.
5. By hand, once, with the fix: hold the real left mouse button (CreateVirtualInput) for 2 seconds at the "low mech 20 ahead". Does it punch?
6. If a line isn't what step 3 says, find out why with the numbers in the line before you report. Don't change the game's code. If the test script itself is wrong, fix it and say what you fixed.
7. `result-punch.md`: both sets of lines side by side, what you saw in the pictures, what you did not do. Push to `claude/project-thread-nw4n1l` (folder `tmp-guns-results/`). Then close your Studio window.
