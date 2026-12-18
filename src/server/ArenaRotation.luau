--!strict
local Lighting = game:GetService("Lighting")
local ServerStorage = game:GetService("ServerStorage")
local Plan = require(script.Parent.ArenaPlan)
local Launch = require(script.Parent.ArenaLaunch)

local Rotation = {}

local function child(parent: Instance, name: string): Instance
	local item = parent:FindFirstChild(name)
	assert(item, `Missing {parent:GetFullName()}.{name}`)
	return item
end

local function names(folder: Instance): { string }
	local result = {}
	local seen: { [string]: boolean } = {}
	for _, item in folder:GetChildren() do
		if item:IsA("Model") or item:IsA("Folder") then
			assert(not seen[item.Name], `Duplicate {item.Name} in {folder.Name}`)
			seen[item.Name] = true
			table.insert(result, item.Name)
		end
	end
	return result
end

local function applySky(preset: Instance)
	-- The kit owns only these four effects. Keep other lighting and post-processing.
	local replacements = {}
	for _, name in { "YardSky", "YardAir", "YardGrade" } do
		table.insert(replacements, child(preset, name):Clone())
	end
	local cover = preset:GetAttribute("CloudCover")
	local density = preset:GetAttribute("CloudDensity")
	local color = preset:GetAttribute("CloudColor")
	assert(
		typeof(cover) == "number" and typeof(density) == "number" and typeof(color) == "Color3",
		"Invalid cloud settings"
	)
	local brightness = preset:GetAttribute("Brightness")
	local clock = preset:GetAttribute("ClockTime")
	local ambient = preset:GetAttribute("Ambient")
	local outdoors = preset:GetAttribute("OutdoorAmbient")
	local wind = preset:GetAttribute("Wind")
	assert(typeof(brightness) == "number" and typeof(clock) == "number", "Missing sky brightness or time")
	assert(
		typeof(ambient) == "Color3" and typeof(outdoors) == "Color3" and typeof(wind) == "Vector3",
		"Invalid sky colors or wind"
	)
	-- A Clouds instance only renders under Terrain. Keep a single active layer there.
	local clouds = workspace.Terrain:FindFirstChild("YardClouds") or Instance.new("Clouds")
	assert(clouds:IsA("Clouds"), "Expected Clouds layer")
	clouds.Name = "YardClouds"
	clouds.Cover = cover
	clouds.Density = density
	clouds.Color = color
	clouds.Enabled = cover > 0
	clouds.Parent = workspace.Terrain
	for _, effect in replacements do
		local old = Lighting:FindFirstChild(effect.Name)
		if old then
			old:Destroy()
		end
		effect.Parent = Lighting
	end
	Lighting.ClockTime = clock
	Lighting.Brightness = brightness
	Lighting.Ambient = ambient
	Lighting.OutdoorAmbient = outdoors
	workspace.GlobalWind = wind
end

-- Called once at the start of each break, after clearing the arena.
function Rotation.prepareBreak(yard: Model)
	assert(yard:GetAttribute("LiftState") ~= "Launching", "Launch in progress")
	local kit = child(ServerStorage, "ScrapyardKit")
	local modules = child(kit, "Modules")
	local skies = child(kit, "Skies")
	local arena = child(yard, "Arena")
	local current = child(arena, "Layout")
	local previous: { string } = {}
	for _, slot in current:GetChildren() do
		local index = slot:GetAttribute("Slot")
		local id = slot:GetAttribute("ModuleId")
		if typeof(index) == "number" and typeof(id) == "string" then
			previous[index] = id
		end
	end
	local locks = child(child(yard, "HangarRing"), "Airlocks"):GetChildren()
	assert(#locks == yard:GetAttribute("Airlocks"), "Missing airlock")
	for _, lock in locks do
		local gate = lock:FindFirstChild("Forcefield")
		assert(
			gate and gate:IsA("BasePart") and gate.CanCollide and gate.CanQuery and gate.Transparency < 1,
			"Missing solid airlock window"
		)
	end
	local sky = current:GetAttribute("Sky")
	assert(typeof(sky) == "string", "Missing current sky name")
	local slotSize = yard:GetAttribute("SlotSize")
	assert(typeof(slotSize) == "number", "Missing SoloYard.SlotSize")
	local plan = Plan.nextLayout(names(modules), names(skies), previous, sky, slotSize)
	local layout = Instance.new("Model")
	layout.Name = "Layout"
	layout:SetAttribute("Sky", plan.sky)
	-- Stage everything off-world so a missing template can't remove the playable map.
	for index, choice in plan.slots do
		local template = child(modules, choice.module)
		assert(template:IsA("Model") and template.PrimaryPart, `Missing module pivot for {choice.module}`)
		local slot = template:Clone()
		slot.Name = string.format("Slot%02d", index)
		slot:SetAttribute("Slot", index)
		slot:SetAttribute("ModuleId", choice.module)
		slot:SetAttribute("QuarterTurns", choice.turns)
		local markers = child(slot, "ScrapSpots"):GetChildren()
		assert(#markers > 0, `Missing Scrap spots in {choice.module}`)
		for _, marker in markers do
			marker:SetAttribute("ScrapWeight", choice.scrapWeight / #markers)
		end
		slot:PivotTo(
			yard:GetPivot() * CFrame.new(choice.x, 0, choice.z) * CFrame.Angles(0, choice.turns * math.pi / 2, 0)
		)
		slot.Parent = layout
	end
	Launch.reset(yard)
	applySky(child(skies, plan.sky))
	current:Destroy()
	layout.Parent = arena
	Launch.survey(yard)
end

return Rotation
