# Look at ten ways to draw a glowing honeycomb ball (15 minutes at most)

A tiny place of its own, not a copy of the game. It shows how Roblox draws meshes with its ForceField, Neon, Glass and own-light materials. The judging happens elsewhere: take the stills, report, change nothing.

## Hard limits

- **No uploads at all.** The meshes and pictures come from a folder of Studio on this PC.
- Never open, save, publish or restore the shared place or any other place. Your own Studio window only, with `balls.rbxlx`. Close it without saving.
- Stills of the Studio game view only, with the MCP tool `screen_capture`. No recording of the screen.
- At most one other Studio window is open beside yours, and 14 GB of memory are free before you open yours. Close only the window you opened, stop only processes you started (by their id), change no Studio-wide setting.
- If anything refuses a step, stop there and report. Look for no way around it.

## Steps

1. New temporary folder: `git fetch origin tmp/comb-studio`, then `git worktree add` for it. Don't touch the checked out branch of `D:\projects\Mecha-Protocol`.
2. Copy everything in `comb-studio/balls/files/` into a new folder `content\textures\mecha-ball-test` of the Studio version that runs (look the path up).
3. Open `comb-studio/balls/balls.rbxlx` in a window of your own. Before Play, write down every error in the Output, above all meshes or pictures that don't load.
   - If the balls are missing or show as grey boxes, the place file can't name a mesh in that folder. Then try this once in Edit, for each `MeshPart` under `Workspace.Try1` to `Try10` and `Tiles`: `AssetService:CreateMeshPartAsync(Content.fromUri(part.MeshId))`, copy `Size`, `CFrame`, `Material`, `Color`, `Transparency`, `TextureID` and `Anchored` over, move its children, and take the old one out. If that fails too, report the message and stop.
4. Start a playtest with one player. Wait for `BALLS ready`, then 15 seconds, so that everything loads.
5. On the **client**, for `n` from 1 to 10: `workspace:SetAttribute("Look", n)`, wait 1 second, one still. For 2, 3, 4 and 10 take a second one 0.7 seconds later, because they may move.
6. `workspace:SetAttribute("Near", true)`: one still each for 2, 3, 5, 6, 8 and 9. Then `Near` to `false`.
7. `Look` 11 (eight single tiles): one still, `workspace:SetAttribute("Shine", true)`, one more. With `Shine` still on: 2, 6, 7 and 8 once each. Then `Shine` to `false`.
8. Set the graphics quality of this play session to level 3 only if a script can do it without changing a Studio setting. Else skip this step. Then 2, 6 and 8 once each.
9. Stop Play, close your window without saving, delete the folder from step 2.
10. Stills as JPG, each under 700 KB, named `look-2.jpg`, `look-2-later.jpg`, `near-2.jpg`, `shine-2.jpg`, `tiles.jpg` and so on, plus `log.txt` with every line that starts with `BALLS` and every error or warning, into `comb-studio/balls/result/`. Push only `tmp/comb-studio`. Report in a few lines what loaded and what didn't.
