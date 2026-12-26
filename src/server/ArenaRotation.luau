--!strict
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")
local TweenService = game:GetService("TweenService")
local Skies = require(ReplicatedStorage.Shared.Skies)
local Ground = require(script.Parent.ArenaGround)
local ArenaWays = require(script.Parent.ArenaWays)
local Plan = require(script.Parent.ArenaPlan)
local Launch = require(script.Parent.ArenaLaunch)

local Rotation = {}

-- The airlock windows frost over while the arena changes, so nobody watches it empty and fill up again.
local FROSTED = 0
local FROST_TIME = 0.4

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

-- The map marks its slots with parts in Arena.ModuleSlots. Without them, the middle of the arena has a 4 by 4 grid.
local function slotPlaces(yard: Model, arena: Instance, slotSize: number): { Plan.Place }
	local folder = arena:FindFirstChild("ModuleSlots")
	if not folder then
		return Plan.grid(slotSize)
	end
	local marks = folder:GetChildren()
	-- The same order every time, so no slot gets the module it had in the last match.
	table.sort(marks, function(a: Instance, b: Instance): boolean
		return a.Name < b.Name
	end)
	local places: { Plan.Place } = {}
	for index, mark in marks do
		assert(mark:IsA("BasePart") and mark.Anchored, `{mark.Name} in ModuleSlots has to be an anchored part`)
		local offset = yard:GetPivot():PointToObjectSpace(mark.Position)
		places[index] = { x = offset.X, z = offset.Z, y = offset.Y }
	end
	return places
end

local function fade(window: BasePart, transparency: number)
	TweenService:Create(window, TweenInfo.new(FROST_TIME), { Transparency = transparency }):Play()
end

-- Puts `effect` into Lighting in place of the last sky's.
local function swap(effect: Instance, name: string)
	local old = Lighting:FindFirstChild(name)
	if old then
		old:Destroy()
	end
	effect.Name = name
	effect.Parent = Lighting
end

-- Sets only the sky's own light and three effects. Other lighting and post-processing stays.
local function applySky(sky: Skies.Sky)
	-- A Clouds instance only renders under Terrain. Keep a single active layer there.
	local clouds = workspace.Terrain:FindFirstChild("YardClouds") or Instance.new("Clouds")
	assert(clouds:IsA("Clouds"), "Expected Clouds layer")
	clouds.Name = "YardClouds"
	clouds.Cover = sky.clouds.cover
	clouds.Density = sky.clouds.density
	clouds.Color = sky.clouds.color
	clouds.Enabled = sky.clouds.cover > 0
	clouds.Parent = workspace.Terrain

	-- Without pictures, Roblox draws its own sky, so there is nothing that could fail to load and leave it black.
	local dome = Instance.new("Sky")
	dome.SkyboxBk, dome.SkyboxDn, dome.SkyboxFt = "", "", ""
	dome.SkyboxLf, dome.SkyboxRt, dome.SkyboxUp = "", "", ""
	swap(dome, "YardSky")

	local air = Instance.new("Atmosphere")
	air.Density = sky.air.density
	air.Haze = sky.air.haze
	air.Glare = sky.air.glare
	air.Color = sky.air.color
	air.Decay = sky.air.decay
	swap(air, "YardAir")

	local grade = Instance.new("ColorCorrectionEffect")
	grade.Contrast = sky.grade.contrast
	grade.Saturation = sky.grade.saturation
	grade.TintColor = sky.grade.tint
	swap(grade, "YardGrade")

	Lighting.ClockTime = sky.clock
	Lighting.GeographicLatitude = Skies.LATITUDE
	Lighting.Brightness = sky.sun
	Lighting.Ambient = sky.ambient
	Lighting.OutdoorAmbient = sky.outdoors
	Lighting.ExposureCompensation = Skies.EXPOSURE
	Lighting.EnvironmentDiffuseScale = Skies.DIFFUSE
	Lighting.EnvironmentSpecularScale = Skies.SPECULAR
	workspace.GlobalWind = sky.wind
end

-- Called once at the start of each break, after clearing the arena. Swaps one module at a time, so the server never
-- stops for all of them at once. Returns when the new arena stands, after a second or two.
function Rotation.prepareBreak(yard: Model)
	assert(yard:GetAttribute("LiftState") ~= "Launching", "Launch in progress")
	local kit = child(ServerStorage, "ScrapyardKit")
	local modules = child(kit, "Modules")
	local arena = child(yard, "Arena")
	local current = child(arena, "Layout")
	local previous: { string } = {}
	local old = current:GetChildren()
	for _, slot in old do
		local index = slot:GetAttribute("Slot")
		local id = slot:GetAttribute("ModuleId")
		if typeof(index) == "number" and typeof(id) == "string" then
			previous[index] = id
		end
	end
	local locks = child(child(yard, "HangarRing"), "Airlocks"):GetChildren()
	assert(#locks == yard:GetAttribute("Airlocks"), "Missing airlock")
	local windows: { BasePart } = {}
	for _, lock in locks do
		local gate = lock:FindFirstChild("Forcefield")
		assert(
			gate and gate:IsA("BasePart") and gate.CanCollide and gate.CanQuery and gate.Transparency < 1,
			"Missing solid airlock window"
		)
		table.insert(windows, gate)
	end
	local sky = current:GetAttribute("Sky")
	assert(typeof(sky) == "string", "Missing current sky name")
	local slotSize = yard:GetAttribute("SlotSize")
	assert(typeof(slotSize) == "number", "Missing SoloYard.SlotSize")
	local places = slotPlaces(yard, arena, slotSize)
	local plan = Plan.nextLayout(names(modules), Skies.names(), previous, sky, slotSize, places)
	-- Check every template first, so a broken one can't remove the playable map.
	local templates: { Model } = {}
	for index, choice in plan.slots do
		local template = child(modules, choice.module)
		assert(template:IsA("Model") and template.PrimaryPart, `Missing module pivot for {choice.module}`)
		assert(#child(template, "ScrapSpots"):GetChildren() > 0, `Missing Scrap spots in {choice.module}`)
		templates[index] = template
	end
	Launch.reset(yard)
	local clear: { [BasePart]: number } = {}
	for _, window in windows do
		clear[window] = window.Transparency
		fade(window, FROSTED)
	end
	yard:SetAttribute("Frosted", true)
	task.wait(FROST_TIME)
	applySky(Skies.list[plan.sky])
	current:SetAttribute("Sky", plan.sky)
	for _, slot in old do
		RunService.Heartbeat:Wait()
		slot:Destroy()
	end
	-- The banks of the last modules were turned into terrain. Put the ground back the way the map has it.
	Ground.restore(yard, places, slotSize, modules)
	for index, choice in plan.slots do
		RunService.Heartbeat:Wait()
		local slot = templates[index]:Clone()
		slot.Name = string.format("Slot%02d", index)
		slot:SetAttribute("Slot", index)
		slot:SetAttribute("ModuleId", choice.module)
		slot:SetAttribute("QuarterTurns", choice.turns)
		local markers = child(slot, "ScrapSpots"):GetChildren()
		for _, marker in markers do
			marker:SetAttribute("ScrapWeight", choice.scrapWeight / #markers)
		end
		slot:PivotTo(
			yard:GetPivot() * CFrame.new(choice.x, choice.y, choice.z) * CFrame.Angles(0, choice.turns * math.pi / 2, 0)
		)
		-- Building it and adding it to the world each take a moment, so they get their own frames.
		RunService.Heartbeat:Wait()
		slot.Parent = current
		Ground.raise(slot)
		-- What lies on the way to this wreck (models/map/wrecks.luau). It belongs to the slot, so it goes away with it.
		local trails = kit:FindFirstChild("Trails")
		local ways = trails and trails:FindFirstChild(slot.Name)
		local way = ways and ways:FindFirstChild(choice.module)
		if way then
			way:Clone().Parent = slot
		end
	end
	Launch.survey(yard)
	ArenaWays.survey(yard)
	-- Each player's device keeps its windows covered until the arena has arrived there too.
	yard:SetAttribute("Frosted", false)
	for window, transparency in clear do
		fade(window, transparency)
	end
end

return Rotation
