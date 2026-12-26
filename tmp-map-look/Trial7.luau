-- A trial of water, acid and ground colors, far away from the arena: run it once in Studio (Edit) after the last map's pictures. It takes a
-- few seconds, prints TRIAL lines and sets the attribute Trial7 of the workspace to "done". Then Trial7View = "mirror", "away", "lowmirror",
-- "lowaway", "ground" or "groundlow" moves the camera.
-- Question 1: plain Metal turns white where it mirrors the sun. Does a rough one, or one that shines a little by itself, keep its color?
-- Question 2: how bright does each material of the ground show the same gray?
local terrain, MaterialService = workspace.Terrain, game:GetService("MaterialService")
local WHITE = "rbxassetid://79931591872664" -- its red, green and blue are 255 everywhere
local BASE = Vector3.new(0, 0, 44000)

local function variant(name, base, details)
	local made = Instance.new("MaterialVariant")
	made.Name, made.BaseMaterial, made.StudsPerTile = name, base, 64
	for property, value in details do
		(made :: any)[property] = value
	end
	made.Parent = MaterialService
	return made
end

local metal, plastic = Enum.Material.Metal, Enum.Material.Plastic
variant("TrialRoughMetal", metal, { RoughnessMap = WHITE, MetalnessMap = WHITE })
variant("TrialRough", plastic, { RoughnessMap = WHITE })
local shine = { EmissiveMaskContent = Content.fromUri(WHITE), EmissiveStrength = 1, EmissiveTint = Color3.new(1, 1, 1) }
variant("TrialShinyMetal", metal, { RoughnessMap = WHITE, MetalnessMap = WHITE })
variant("TrialShiny", plastic, { RoughnessMap = WHITE })
for _, name in { "TrialShinyMetal", "TrialShiny" } do
	for property, value in shine do
		local ok, why = pcall(function()
			(MaterialService:FindFirstChild(name) :: any)[property] = value
		end)
		if not ok then
			print(`TRIAL {name} has no {property}: {why}`)
		end
	end
end

-- From the left as `away` sees them: Metal, rough Metal, rough Plastic, rough Metal with its own light, rough Plastic with its own light.
-- The rows from the back: dark acid, light acid, water.
local KINDS = {
	{ metal, "" },
	{ metal, "TrialRoughMetal" },
	{ plastic, "TrialRough" },
	{ metal, "TrialShinyMetal" },
	{ plastic, "TrialShiny" },
}
for row, color in { Color3.fromRGB(41, 62, 26), Color3.fromRGB(95, 140, 50), Color3.fromRGB(37, 59, 66) } do
	for index, kind in KINDS do
		local tile = Instance.new("Part")
		tile.Name, tile.Anchored = `Trial{index}`, true
		tile.Size, tile.Color = Vector3.new(290, 4, 290), color
		tile.Material, tile.MaterialVariant = kind[1], kind[2]
		tile.Position = BASE + Vector3.new((index - 3) * 300, 0, (row - 2) * 300)
		tile.Parent = workspace
	end
end

-- Sixteen fields of ground in the same gray, four in a row: the first four are the row farthest away as `ground` sees them.
local GROUND = BASE + Vector3.new(0, 0, 9000)
local FIELDS = {
	{ "Sand", "Ground", "Mud", "Salt" },
	{ "Rock", "Slate", "Basalt", "Sandstone" },
	{ "Cobblestone", "Limestone", "LeafyGrass", "Grass" },
	{ "Snow", "Glacier", "Ice", "Asphalt" },
}
for row, names in FIELDS do
	for column, name in names do
		local material = (Enum.Material :: any)[name]
		terrain:SetMaterialColor(material, Color3.fromRGB(100, 100, 100))
		terrain:FillBlock(
			CFrame.new(GROUND + Vector3.new((column - 2.5) * 256, 0, (row - 2.5) * 256)),
			Vector3.new(256, 32, 256),
			material
		)
	end
end

local sun = game:GetService("Lighting"):GetSunDirection()
local flat = Vector3.new(sun.X, 0, sun.Z).Unit
print(`TRIAL sun direction {sun}`)
local VIEWS = {
	mirror = { BASE + Vector3.new(-sun.X, sun.Y, -sun.Z) * 1500, BASE },
	away = { BASE + sun * 1500, BASE },
	lowmirror = { BASE - flat * 1500 + Vector3.new(0, 200, 0), BASE },
	lowaway = { BASE + flat * 1500 + Vector3.new(0, 200, 0), BASE },
	ground = { GROUND + Vector3.new(0, 900, 750), GROUND },
	groundlow = { GROUND + Vector3.new(0, 200, 1100), GROUND },
}
workspace:GetAttributeChangedSignal("Trial7View"):Connect(function()
	local view = VIEWS[workspace:GetAttribute("Trial7View")]
	local camera = workspace.CurrentCamera
	camera.CameraType, camera.FieldOfView = Enum.CameraType.Scriptable, 70
	camera.CFrame = CFrame.lookAt(view[1], view[2])
	print(`TRIAL view {workspace:GetAttribute("Trial7View")}`)
end)
workspace:SetAttribute("Trial7", "done")
print("TRIAL done")
