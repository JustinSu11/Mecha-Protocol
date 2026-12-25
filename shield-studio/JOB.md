# Look at the new honeycomb shield in a local copy, second round (25 minutes at most)

The first round (`result-1`) found that bubbles from before the meshes had loaded had no lines. That is fixed, and the flash of
a big hit is smaller. Close the window of the first round, build the place again and take all stills again.

Takes stills of an effect. The judging happens elsewhere. Change no game code: report.

## Hard limits

- **No uploads at all.** The three meshes come from a folder of Studio on this PC.
- Never open, save, publish or restore the shared place. Work in your own Studio window with a local copy.
- Stills of the Studio game view only, with the MCP tool `screen_capture`. No recording of the screen.
- At most one other Studio window is open beside yours. Before you open yours: 17 GB of memory free and 20 GB on drive C. Stop Play below 5 GB free. Close only the window you opened, stop only processes you started (by their id), change no Studio-wide setting.
- No lune tests on this PC. If anything refuses a step, stop there and report. Look for no way around it.

## Steps

1. New temporary folder, without touching the checked out branch of `D:\projects\Mecha-Protocol`: `git fetch origin tmp/shield-studio`, then `git worktree add` for it.
2. Map: copy the newest local map that the alpha test uses, `everything-test.rbxl` or `everything-map.rbxl` in the folder of the `tmp/everything-round` job, or `D:\projects\mp-weak-swap-2\base.rbxl`. Only copy it, never edit it. Say which one.
3. If they aren't there any more: copy the six files in `shield-studio/files/` into a new folder `content\textures\mecha-shield-test` of the Studio version that runs (look the path up).
4. `rojo build default.project.json -o code.rbxl` (`~/.rokit/bin`), then `lune run shield-studio/place.luau <map copy> code.rbxl shield-test.rbxl`. Open `shield-test.rbxl` in a window of your own and start a playtest with one player.
5. Wait for `COMB stage ready` (server), `COMB ready`, `SHIELDS ready`, three lines that start with `COMB mesh`, and `COMBSPEED ready`. Then wait 20 seconds.
6. For each name: on the **client**, `workspace:SetAttribute("CombShow", name)`, wait for `COMB READY <name>`, and take the still **within 20 seconds** of it. The effect stands still meanwhile.
   `Tiles`, `Calm 1`, `Hit 0.04`, `Hit 0.12`, `Hit 0.3`, `Break 0.1`, `Break 0.19`, `Break 0.23`, `Break 0.3`, `Break 0.45`, `Break 0.7`, `Break 1.1`, `Break 1.5`, `Big Calm 1`, `Big Hit 0.12`, `Big Break 0.19`, `Big Break 0.35`
   If `Calm 1` shows no ball with lines around both mechs, stop after `Hit 0.12` and report the lines at once.
7. On the client `workspace:SetAttribute("CombTile", "TileSolid")`, then `Hit 0.12` and `Break 0.35`. Then `"TileEdge"`, the same two. Then `"ShieldTile"`.
8. `workspace:SetAttribute("CombPhone", true)`, then `Hit 0.12` and `Break 0.35`. Then `CombPhone` to `nil`.
9. `Bot1`: six stills while it fights. Every bot has a shield here, and it comes back 3 seconds after it broke. At least two stills should show hexagons around a hit or a shield that breaks. If Bot1 stands around alone, take another one, `Bot2` to `Bot8`.
10. `CombShow` to `""`. Collect every line that starts with `COMB` or `SHIELDS`, and **every error or warning that names Honeycombs, Honeycomb, Shields, EffectMeshes, FxMeshes, Bursts, Hits or Vfx**, or a mesh or picture that doesn't load, with its stack.
11. Close your window without saving and delete the folder from step 3. Put the stills (JPG, each under 900 KB, named after what they show) and `log.txt` into `shield-studio/result-2/`. Push them to `tmp/shield-studio` after step 6 already, and again at the end. Push only that branch. Report in a few lines.
