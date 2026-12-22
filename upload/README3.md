# Third, short turn (10 minutes): softer patterns, and pictures of all blocks

Justin approved the patterns as they look in `reference/four-kinds-2.jpg` ("Yeah looks better", 2026-12-22 06:21 UTC), after "For light and compact, the surface is too hard, make it lighter/not as dark." In Studio's light the lines came out about twice as dark as that. These pictures are softer. Never publish. Leave scripts and the map alone.

## 1. In the local copy, in edit mode

1. Pull `tmp/body-blocks-upload` and put its code into the local copy. If the 24 new looks and the new Extinction block aren't in its PartModels, build them with the same plugins (they reuse the meshes).
2. Upload the four color pictures `Light_color.png`, `LightHalf_color.png`, `Compact_color.png` and `CompactHalf_color.png` from `upload/surfaces`. The normal pictures and the heavy ones didn't change.
3. Set `ColorMap` of `LightBlock`, `LightBlockHalf`, `CompactBlock` and `CompactBlockHalf` in MaterialService to the new ids.
4. Build the gallery:

```lua
local Shared = game.ReplicatedStorage.Shared
local PartBlock = require(Shared.PartBlock)
local AT = CFrame.new(0, 4000, 0)
local old = workspace:FindFirstChild("BlockGallery")
if old then old:Destroy() end
local gallery = Instance.new("Folder")
gallery.Name = "BlockGallery"
gallery.Parent = workspace
local floor = Instance.new("Part")
floor.Anchored, floor.Size, floor.CFrame = true, Vector3.new(900, 2, 600), AT * CFrame.new(0, -1, 100)
floor.Color, floor.Material = Color3.fromRGB(70, 78, 88), Enum.Material.SmoothPlastic
floor.Parent = gallery
local function put(id: string, spot: Vector3, coat, size: Vector3?)
	local block = PartBlock.create(id, 1, AT * CFrame.new(spot), coat)
	if size then block.Size = size end
	block.Parent = gallery
	for _, item in block:GetDescendants() do
		if item:IsA("BasePart") then item.Anchored = true end
	end
	block.Anchored = true
end
for place, prefix in { "", "Heavy", "Light", "Compact" } do
	for row, coat in { false, { 4, 4, 4 } } do
		local x, z, paint = (place - 2.5) * 80, (row - 1) * 90, coat or nil
		put(prefix .. "JunkCube", Vector3.new(x, 10, z), paint, Vector3.new(50, 20, 40))
		for step = -2, 2 do
			put(prefix .. "JunkSlope", Vector3.new(x + step * 10, 5, z - 25), paint)
		end
		put(prefix .. "JunkPyramid", Vector3.new(x - 10, 25, z), paint)
		put(prefix .. "JunkPyramid", Vector3.new(x + 10, 25, z), paint)
		put(prefix .. "JunkRoundSlope", Vector3.new(x, 25, z - 10), paint)
	end
end
for place, grade in { "Junk", "Salvage", "Street", "Riot", "Military", "Siege", "Warlord", "Colossus", "Cataclysm", "Extinction", "God", "Forbidden" } do
	for row, design in { "", "2", "3" } do
		put(`{grade}Frame{design}`, Vector3.new((place - 6.5) * 32, 10 + (3 - row) * 26, 260))
	end
end
```

   The slopes should run down toward the camera at the front. If they face another way, turn them, and say so.
5. Pictures, without any interface on them, in normal daylight:
   - `gallery-kinds.jpg`: all four kinds, bare in front and painted behind, from a height like in the reference. If the painted ones are hidden, take them as a second picture, `gallery-kinds-painted.jpg`.
   - `gallery-kinds-close.jpg`: light and compact close by.
   - `gallery-looks-1.jpg` and `gallery-looks-2.jpg`: the 36 looks, six grades in each.
   - `gallery-extinction.jpg`: the three Extinction blocks close by.
6. Compare the kinds with the reference: the lines on light and compact should be about as soft as there, bare and painted, and the four kinds still easy to tell apart. If the lines are still clearly darker or too faint, stop and send the pictures before step 2.

## 2. In the shared place

Backup version, set the four `ColorMap`s to the same ids, save, check the newest version, close. Nothing else changes.

## 3. Send back

The four picture ids, both version numbers, and the pictures in `upload/pictures3` on your branch. Delete the gallery and close the local copy. Say when Studio is free.
