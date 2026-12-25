# What the new honeycomb shields cost (25 minutes at most)

Only when the coordinator's quiet slot runs: no other window in Play. Change no game code: report.

## Hard limits

- **No uploads at all.** The three meshes come from a folder of Studio on this PC.
- Never open, save, publish or restore the shared place. Work in your own Studio window with a local copy.
- Stills of the Studio game view only, with the MCP tool `screen_capture`. No recording of the screen.
- At most one other Studio window is open, and it isn't in Play. Before you open yours: 17 GB of memory free and 20 GB on drive C. Stop Play below 5 GB free. Close only the window you opened, stop only processes you started (by their id). Put the graphics level of your window back at the end.
- No lune tests on this PC. If anything refuses a step, stop there and report. Look for no way around it.

## Steps

1. Update your worktree of `tmp/shield-studio`. Copy the six files in `shield-studio/files/` into `content\textures\mecha-shield-test` of the Studio version that runs.
2. `rojo build default.project.json -o code.rbxl`. A fresh `git archive` of `tmp/arena-look`, and in its `tmp-arena-look` folder: `lune run trial.luau <everything-map.rbxl of the tmp/everything-round job> <code.rbxl> <speed-arena.rbxl>`. If that map isn't there, take the arena file that the last frame rate test of the arena used, and say which one.
3. In the worktree: `lune run shield-studio/shields-into.luau <speed-arena.rbxl> <speed-shields.rbxl>`. It says `the arena's test starts the shields too`.
4. Open `speed-shields.rbxl` in a window of your own. In Edit `workspace:SetAttribute("ArenaSkip", true)`, then Play with one player. Wait for `RESULT done` (32 bots fight then), three lines `COMB mesh`, and `COMBSPEED ready`. Window in front, mouse still, highest graphics level.
5. **The slowest view.** On the server `workspace:SetAttribute("ArenaView", "low")`, wait 10 seconds. On the client `workspace:SetAttribute("CombWall", 40)`. It takes 2 minutes, until `COMBWALL done`. Take one still while a `hits` or `breaks` turn runs. Do the same with `ArenaView` = `"giant"`.
6. **Weak devices.** Graphics level 3, `ArenaView` = `"low"`, `CombWall` = 40 again. Then level 1. Then the highest level again.
7. **A real fight.** `ArenaView` = `"Bot5"` (over a bot's shoulder; take another bot if nothing happens around it). On the client `workspace:SetAttribute("CombSpeed", 3)`, 75 seconds, until `COMBSPEED done`. One still of a fight with several shields.
8. One more look at the break, in any view with bots close by, or better in the place of the last round (`place.luau`, as in `JOB.md`) if there is time left: `CombShow` = `"Break 0.23"`, `"Break 0.3"`, `"Break 0.45"`, `"Big Break 0.35"`, a still of each. The white flash has to be small now.
9. Collect every line that starts with `COMBWALL`, `COMBSPEED`, `SHIELDS` or `COMB`, and every error or warning that names Honeycombs, Honeycomb, Shields, EffectMeshes, FxMeshes, Bursts, Hits or Vfx, with its stack.
10. Close your window without saving, delete the folder from step 1. Stills (JPG, each under 900 KB) and `log.txt` into `shield-studio/result-speed/`, push only `tmp/shield-studio`, and report in a few lines.
