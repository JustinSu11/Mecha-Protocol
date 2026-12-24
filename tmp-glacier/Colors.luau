--!nocheck
-- For the test copy only, in Edit: how much each terrain material changes the color it gets. Every material of the eight maps
-- as a square of 200 studs in one row, high over the arena, all in one color, and under each a plate of plain plastic in the
-- same color. The camera looks straight down.
--   colors(yard, Color3.fromRGB(128, 128, 128)) shows the row. Without a color it takes the row away and gives the map its
--   own colors back.
local Map = require(script.Parent.Map)
local NAMES = {
	"Sand",
	"Ground",
	"Mud",
	"Salt",
	"Rock",
	"Slate",
	"Basalt",
	"Snow",
	"Glacier",
	"LeafyGrass",
	"Limestone",
	"Pavement",
	"CrackedLava",
}
local WIDE, THICK, OVER, ROOM = 200, 40, 3000, 2800

return function(yard, color)
	local terrain = workspace.Terrain
	local middle = yard.Arena:GetAttribute("Middle") + Vector3.new(0, OVER, 0)
	local old = workspace:FindFirstChild("ColorRow")
	if old then
		old:Destroy()
	end
	if not color then
		terrain:FillBlock(CFrame.new(middle), Vector3.new(ROOM, THICK * 4, WIDE * 4), Enum.Material.Air)
		for _, kind in Map.kinds do
			terrain:SetMaterialColor(kind.material, kind.color)
		end
		return "the row is gone"
	end
	local row = Instance.new("Folder")
	row.Name = "ColorRow"
	for index, name in NAMES do
		local at = middle + Vector3.new((index - 7) * WIDE, 0, -WIDE / 2)
		local material = Enum.Material[name]
		terrain:SetMaterialColor(material, color)
		terrain:FillBlock(CFrame.new(at), Vector3.new(WIDE, THICK, WIDE), material)
		local plate = Instance.new("Part")
		plate.Name = name
		plate.Anchored = true
		plate.Material, plate.Color = Enum.Material.Plastic, color
		plate.Size = Vector3.new(WIDE, THICK, WIDE)
		plate.Position = at + Vector3.new(0, 0, WIDE)
		plate.Parent = row
	end
	row.Parent = workspace
	local camera = workspace.CurrentCamera
	local size = camera.ViewportSize
	local far = 2500
	camera.CameraType = Enum.CameraType.Scriptable
	camera.FieldOfView = math.deg(2 * math.atan(ROOM / 2 / far * size.Y / size.X))
	camera.CFrame = CFrame.lookAt(middle + Vector3.new(0, far, 0), middle, Vector3.new(0, 0, -1))
	camera.Focus = CFrame.new(middle)
	return table.concat(NAMES, ", ")
end
