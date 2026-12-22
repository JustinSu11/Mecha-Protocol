# Second turn: speed fix, four kinds of block, surfaces and 24 looks (branch tmp/body-blocks-upload, never merged)

Justin's own words, typed in the project chat:
- 2026-12-22 04:26 UTC: "Upload the parts whose look I approved, now and later, plus the five fixed pictures for the arena and hangar. Swap out the old parts, save Dock 01 when it passes its test, and save it all in the shared place. Make a backup first and don't publish."
- 2026-12-22 05:42 UTC: "Lastly the body blocks look good" (the 24 extra blocks)
- 2026-12-22 05:43 UTC: "Also yes on those shapes and rods too"
- 2026-12-22 06:21 UTC: "Yeah looks better" (the surfaces of the four kinds, `reference/four-kinds-2.jpg`)

Never publish. Only touch the things named here. Measure first, in a local copy, and upload into the shared place only what the steps below allow. The scripts of the shared place are not yours to sync.

## 1. Prepare the local copy

Use the same local test place as last time (worktree D:\projects\mp-body-blocks; pull this branch), with this branch's code.

1. **The four shapes:** put `upload/MechaShapes2.rbxmx` (batch shapes2) into the Plugins folder, open the LOCAL copy, set Workspace attribute BuildKitModels = true. It uploads JunkSlope, JunkCorner, JunkInnerCorner and JunkPyramid, one mesh each. Keep the MESH lines. Then take the plugin out of the folder again.
2. **The surfaces:** upload the twelve pictures in `upload/surfaces` (keep the ids of the six you have already; the `Half` ones are the same patterns moved by half a tile, for the slopes and round shapes) (small web server on 127.0.0.1, then the Studio connector's upload_image). Put the ids in here and run it with execute_luau in edit mode:

```lua
local ids = {
	HeavyBlock = { "COLOR", "NORMAL" }, LightBlock = { "COLOR", "NORMAL" }, CompactBlock = { "COLOR", "NORMAL" },
	HeavyBlockHalf = { "COLOR", "NORMAL" }, LightBlockHalf = { "COLOR", "NORMAL" }, CompactBlockHalf = { "COLOR", "NORMAL" },
}
local MaterialService = game:GetService("MaterialService")
for name, maps in ids do
	local variant = MaterialService:FindFirstChild(name) or Instance.new("MaterialVariant")
	variant.Name = name
	variant.BaseMaterial = Enum.Material.Metal
	variant.StudsPerTile = 10
	variant.MaterialPattern = Enum.MaterialPattern.Regular
	variant.ColorMap = "rbxassetid://" .. maps[1]
	variant.NormalMap = "rbxassetid://" .. maps[2]
	variant.Parent = MaterialService
end
```

3. **Hit boxes:** the code uses a mesh as the block that gets hit only if its CollisionFidelity is Box. In edit mode:

```lua
local PartModels = game.ReplicatedStorage.PartModels
local changed = 0
for _, model in PartModels:GetChildren() do
	if model:GetAttribute("FromKit") and (model.Name:match("Frame%d?$") and model.Name ~= "DockFrame" or model.Name:match("Rod") or table.find({ "JunkPoint", "JunkCutCorner", "JunkRoundSlope", "JunkRoundCorner", "JunkRoundInner", "JunkHollowSlope", "JunkHollowCorner", "JunkHollowInner", "JunkCone", "JunkSlope", "JunkCorner", "JunkInnerCorner", "JunkPyramid" }, model.Name)) then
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

## 2. Measure and look, in the local copy

1. Set Workspace attributes MechTest = 0 and CrowdBench = true and press Play. About 9 minutes, two rounds. Keep every `CROWD |` line. The "four kinds" setups have the surfaces on. Use the same window size as last time (1038 x 1069) and close the Roblox player if it isn't in use by Justin.
2. Look at ShowMech at about (0, 3000, 700) from the front, side, back and top, and close by at a shape next to a block. Nothing may be missing, doubled, moved or in another color than in last time's pictures. Aim at a slope's empty corner and check that the crosshair and shots still hit its box. Watch the starter mech walk: its body blocks still bob with every step, and no gap opens between them.
3. Look at ShowMedium, ShowHeavy, ShowLight and ShowCompact at about (-270 to 270, 3000, 900). Compare them with `reference/four-kinds-2.jpg`. Report exactly, with a close picture of each:
   - whether one tile covers one cell, and whether tiles start at the edges of the cells or are half a cell off, on single cubes and on big joined ones
   - whether slopes and round shapes show the pattern, and how it is turned
   - whether the lines on Light and Compact are as soft as in the picture, and whether anything looks black or mirror-like
   - whether painted floors keep the pattern
4. Shoot parts off one mech until it breaks apart, and check that broken blocks fall with all their pieces.
5. Open the builder in the hangar and press PARTS, then STRUCTURE. Compare with `reference/builder-four-kinds-2.jpg` at PC size, and in the device emulator on a phone on its side and upright. Press each of the four kinds, search for "slope", place a heavy slope, press LIGHT with it in hand and place that. Nothing overlaps, no text is cut off, and the output shows no error.

## 3. Upload into the shared place

Only what looked right above:

1. Save a backup version of the live state and write down its number.
2. The four shapes, with the same plugin (it reuses the meshes). If a model of one of those names exists already, move it to ServerStorage.OldPartModels first.
3. The surfaces, with the snippet and the same ids, if 2.3 showed whole tiles that start at the edges of the cells and no black. Otherwise leave them out and say so.
4. The 24 extra blocks, only if every line, "mostly shapes B" included, reached 58 FPS or more in both rounds: put `upload/MechaBodyBlocks2.rbxmx` (batch bodyblocks2) into the Plugins folder, set BuildKitModels = true, and wait for all 24 models. If the test falls short, don't upload them and say so.
5. The Extinction block again, with wider light between its ribs (`reference/extinction-wider.jpg`, asked for by the art director; Justin approved this block's look, and its shape and size stay): move `ExtinctionFrame` to ServerStorage.OldPartModels as `ExtinctionFrame_v165`, put `upload/MechaExtinction2.rbxmx` (batch extinction2) into the Plugins folder, set BuildKitModels = true and wait for the one model. This doesn't depend on the speed test. Keep its MESH lines.
6. Run the hit box snippet there. It prints BOX 68, or BOX 167 with the 24 extra blocks. It changes nothing players see.

Then save, don't publish, and write down the version number.

## 4. Send back

All MESH lines, the picture ids, both version numbers, the CROWD lines, what every look in step 2 showed, errors in the output, and pictures (commit them under upload/pictures2 on the branch you may push to). Take the plugins out of the Plugins folder, close the local copy, and say when Studio is free.
