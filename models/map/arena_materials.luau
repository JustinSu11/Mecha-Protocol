--!nocheck
-- Puts the arena's own textures (arena_textures.py) on the map: `require(...)()` in Studio, after cover.luau.
--
-- Mechs paint with CorrodedMetal too, so the plate goes on part by part: the module templates in
-- ServerStorage.ScrapyardKit.Modules, and the Layout, Dressing and Cover of the arena. Sandstone and Rock pieces get
-- the rock texture. Terrain materials are used by nothing else, so they get the rock and dirt as overrides.

local MaterialService = game:GetService("MaterialService")

-- Uploaded on 2026-12-21. Each set is color, normal, roughness and, for the plate, metalness.
local IDS = {
	rust = { 71189502139171, 115872670295449, 123664464588135, 115955288796611 },
	rock = { 94504104482948, 102730077448142, 118222653268488 },
	-- The same rock for the terrain, without see-through places: rock_ground_color of arena_textures.py. The terrain draws
	-- black where a picture is see-through, which made the rock ground nearly black. Not uploaded yet, so that ground
	-- keeps Roblox's own rock until its id stands here, followed by the normal and roughness ids of `rock`.
	rockGround = nil,
	dirt = { 138594951876413, 116356885889742, 77770858762318 },
}
local TERRAIN = {
	{ "Ground", "dirt", 64 },
	{ "Sand", "dirt", 64 },
	{ "Mud", "dirt", 48 },
	{ "Rock", "rockGround", 56 },
	{ "Slate", "rockGround", 48 },
	{ "Basalt", "rockGround", 48 },
}

local function variant(name, base, set, studs, overlay)
	local v = MaterialService:FindFirstChild(name) or Instance.new("MaterialVariant")
	v.Name = name
	v.BaseMaterial = base
	v.StudsPerTile = studs
	v.MaterialPattern = Enum.MaterialPattern.Organic
	v.ColorMap = `rbxassetid://{set[1]}`
	v.NormalMap = `rbxassetid://{set[2]}`
	v.RoughnessMap = `rbxassetid://{set[3]}`
	if set[4] then
		v.MetalnessMap = `rbxassetid://{set[4]}`
	end
	if overlay then
		-- The part's own color shows where the picture is clear, so the modules keep their colors.
		v.AlphaMode = Enum.AlphaMode.Overlay
	end
	v.Parent = MaterialService
end

return function()
	variant("YardRust", Enum.Material.CorrodedMetal, IDS.rust, 40, true)
	variant("YardRock", Enum.Material.Rock, IDS.rock, 56, true)
	for _, t in TERRAIN do
		local name = ""
		if IDS[t[2]] then
			name = "YardTerrain" .. t[1]
			variant(name, Enum.Material[t[1]], IDS[t[2]], t[3], false)
		end
		MaterialService:SetBaseMaterialOverride(Enum.Material[t[1]], name)
	end
	local arena = workspace.SoloYard.Arena
	local roots = { game:GetService("ServerStorage").ScrapyardKit.Modules, arena.Layout, arena.Dressing }
	if arena:FindFirstChild("Cover") then
		table.insert(roots, arena.Cover)
	end
	local count = 0
	for _, root in roots do
		for i, d in root:GetDescendants() do
			if d:IsA("BasePart") and d.MaterialVariant == "" then
				if d.Material == Enum.Material.CorrodedMetal then
					d.MaterialVariant = "YardRust"
					count += 1
				elseif d.Material == Enum.Material.Sandstone or d.Material == Enum.Material.Rock then
					d:SetAttribute("MaterialBefore", d.Material.Name)
					d.Material = Enum.Material.Rock
					d.MaterialVariant = "YardRock"
					count += 1
				end
			end
			if i % 3000 == 0 then
				task.wait()
			end
		end
	end
	return count
end
