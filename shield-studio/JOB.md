# Look at the softer honeycomb shield in a local copy, third round (15 minutes at most)

Justin found the shield of the second round "a little too hard": it should be faint, and hexagons should only show while the
wave of a hit passes over them. So the lines on the bubble are gone, and everything is softer. Build the place again.

Takes stills of an effect. The judging happens elsewhere. Change no game code: report.

## Hard limits

- **No uploads at all.** The two meshes come from a folder of Studio on this PC.
- Never open, save, publish or restore the shared place. Work in your own Studio window with a local copy.
- Stills of the Studio game view only, with the MCP tool `screen_capture`. No recording of the screen.
- At most one other Studio window is open beside yours. Before you open yours: 17 GB of memory free and 20 GB on drive C. Stop Play below 5 GB free. Close only the window you opened, stop only processes you started (by their id), change no Studio-wide setting.
- No lune tests on this PC. If anything refuses a step, stop there and report. Look for no way around it.

## Steps

1. Update your worktree of `tmp/shield-studio`, without touching the checked out branch of `D:\projects\Mecha-Protocol`.
2. Map: the one of the second round, or copy the newest `everything-map.rbxl` of the `tmp/everything-round` job. Only copy it, never edit it. Say which one.
3. Copy `ShieldBall.mesh` and `ShieldTile.mesh` from `shield-studio/files/` into `content\textures\mecha-shield-test` of the Studio version that runs, over older ones that you put there.
4. `rojo build default.project.json -o code.rbxl` (`~/.rokit/bin`), then `lune run shield-studio/place.luau <map copy> code.rbxl shield-test-3.rbxl`. Open it in a window of your own and start a playtest with one player.
5. Wait for `COMB stage ready` (server), `COMB ready`, `SHIELDS ready` and two lines that start with `COMB mesh`. Then wait 20 seconds.
6. For each name: on the **client**, `workspace:SetAttribute("CombShow", name)`, wait for `COMB READY <name>`, and take the still **within 20 seconds** of it. The effect stands still meanwhile.
   `Calm 1`, `Hit 0.04`, `Hit 0.12`, `Hit 0.3`, `Hit 0.5`, `Break 0.1`, `Break 0.19`, `Break 0.25`, `Break 0.45`, `Break 0.8`, `Big Calm 1`, `Big Hit 0.3`, `Big Break 0.25`
7. How faint the bubble is: on the client `workspace:SetAttribute("CombClear", 0.3)`, then `Calm 1` and `Hit 0.3`. Then `0.7`, the same two. Then `nil`.
8. `Bot1`: four stills while it fights, at least two of them with a hit on a shield.
9. `CombShow` to `""`. Collect every line that starts with `COMB` or `SHIELDS`, and **every error or warning that names Honeycombs, Honeycomb, Shields, EffectMeshes, FxMeshes, Bursts, Hits or Vfx**, or a mesh or picture that doesn't load, with its stack.
10. Close your window without saving. Take the two files of step 3 out again. Put the stills (JPG, each under 900 KB, named after what they show) and `log.txt` into `shield-studio/result-3/`. Push only `tmp/shield-studio`: after step 6 already, and again at the end. Report in a few lines.
