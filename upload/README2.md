# Second turn: speed fix, four shapes and 24 more body blocks (branch tmp/body-blocks-upload, never merged)

Justin's own words, typed in the project chat:
- 2026-12-22 04:26 UTC: "Upload the parts whose look I approved, now and later, plus the five fixed pictures for the arena and hangar. Swap out the old parts, save Dock 01 when it passes its test, and save it all in the shared place. Make a backup first and don't publish."
- 2026-12-22 05:42 UTC, about the pictures of the 24 new blocks: "Lastly the body blocks look good"
- 2026-12-22 05:43 UTC: "Also yes on those shapes and rods too"

Never publish. Only touch the models named here. Measure first, and upload into the shared place only what the steps below allow.

## 1. Measure in a local copy

Use the same local test place as last time (worktree D:\projects\mp-body-blocks; pull this branch), with this branch's code.

1. The four new shapes: put `upload/MechaShapes2.rbxmx` (batch shapes2) into the Plugins folder, open the LOCAL copy, set Workspace attribute BuildKitModels = true. It uploads JunkSlope, JunkCorner, JunkInnerCorner and JunkPyramid, one mesh each. Keep the MESH lines. Then take the plugin out of the folder again.
2. The code uses a mesh as the block that gets hit only if its CollisionFidelity is Box. Set it once on the 26 models from last time, with execute_luau in edit mode:

```lua
local PartModels = game.ReplicatedStorage.PartModels
local changed = 0
for _, model in PartModels:GetChildren() do
	if model:GetAttribute("FromKit") and (model.Name:match("Frame$") and model.Name ~= "DockFrame" or model.Name:match("Rod") or table.find({ "JunkPoint", "JunkCutCorner", "JunkRoundSlope", "JunkRoundCorner", "JunkRoundInner", "JunkHollowSlope", "JunkHollowCorner", "JunkHollowInner", "JunkCone", "JunkSlope", "JunkCorner", "JunkInnerCorner", "JunkPyramid" }, model.Name)) then
		for _, item in model:GetDescendants() do
			if item:IsA("MeshPart") then
				item.CollisionFidelity = Enum.CollisionFidelity.Box
				changed += 1
			end
		end
	end
end
print("BOX", changed)
```

It should print BOX 68. If the property can't be set there, say so and stop: rebuilding the models with the plugin from known mesh IDs sets it too.

3. Set Workspace attributes MechTest = 0 and CrowdBench = true and press Play. About 9 minutes, two rounds. Keep every `CROWD |` line. Use the same window size as last time (1038 x 1069) and close the Roblox player if it isn't in use by Justin.
4. Look at ShowMech at about (0, 3000, 700) from the front, side, back and top, and close by at a shape next to a block. Compare with last time's pictures: nothing may be missing, doubled, moved or in another color. Aim at a slope's empty corner and check that the crosshair and shots still hit its box. Watch the starter mech walk: its body blocks still bob with every step, and no gap opens between them.
5. Shoot parts off one mech until it breaks apart, and check that broken blocks fall with all their pieces.

## 2. Upload into the shared place

Only if 1 looks right:

1. Save a backup version of the live state and write down its number.
2. The four shapes, with the same plugin (it reuses the meshes). If a model of one of those names exists already, move it to ServerStorage.OldPartModels first.
3. Run the snippet from step 1.2 there too. It changes nothing players see.

Only if "shapes A" and "70 body blocks" both reach at least 58 FPS in both rounds:

4. `upload/MechaBodyBlocks2.rbxmx` (batch bodyblocks2): 24 models, 99 meshes, `<Grade>Frame2` and `<Grade>Frame3` for all twelve grades. No KEPT line, nothing missing. They already come with CollisionFidelity Box. Nothing gets swapped out: they stand next to the first designs.

Then save, don't publish, and write down the version number. If the numbers are lower, leave out step 4 and report.

## 3. Send back

All MESH lines, both version numbers, the CROWD lines, what steps 4 and 5 showed, errors in the output, and pictures (commit them under upload/pictures2 on the branch you may push to). Take the plugins out of the Plugins folder, close the local copy, and say when Studio is free.
