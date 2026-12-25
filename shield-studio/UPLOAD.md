# Upload the two shield models (10 minutes)

Only once Justin typed that the ball and the hexagon tile of the shield may be uploaded, and the alpha gate said that the shared place is free for it.

## Hard limits

- Upload exactly these two meshes, each once: `Fx.ShieldBall` and `Fx.ShieldTile`. Nothing else: no pictures, no other mesh, no second try of one that printed an id.
- Change, save, publish or restore nothing in the shared place. The plugin adds nothing to it.
- At least 17 GB of memory and 20 GB on drive C free before opening a window. Close only the window you opened. If anything refuses a step, stop there and report. Look for no way around it.

## Steps

1. Update your worktree of `tmp/shield-studio`. Copy `shield-studio/upload/FxShield.rbxmx` into `%LOCALAPPDATA%\Roblox\Plugins`.
2. Open the shared place in one window (only if no other window has it open). The plugin uploads by itself and prints `MESH Fx.ShieldBall <id>` and `MESH Fx.ShieldTile <id>`, then `Mecha models: every mesh is uploaded.`
3. Take the plugin out of the folder again. Close your window without saving.
4. Check in your own local copy (`shield-test-3.rbxl` of `JOB.md`), in Edit: `AssetService:CreateMeshPartAsync(Content.fromAssetId(<id>))` for both. Give each `Material = Neon` and `Size * 20`, put them side by side in front of the sky, and take one still. The tile has to be nearly clear in its middle, with a soft line around it. If it is solid all over, say so first in your report.
5. Write both ids into `shield-studio/upload/ids.txt`, add the still, push only `tmp/shield-studio`, and report the ids.
