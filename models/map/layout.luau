--!nocheck
-- Reads where everything in the hangar ring stands, for docs/maps/hangar-layout.json. tests/entrances.luau checks that
-- file, so export it again after every change to the docks, the practice arenas or the bays.
--
-- Run it in Studio: `require(layout)(workspace.SoloYard)` returns the JSON. It changes nothing. Numbers are world studs:
-- `cf` is x, y, z and the 9 rotation numbers, `s` is the size, `col` means it blocks movement, and `standing` lists what
-- reaches the floor and is higher than 4 studs.

local HttpService = game:GetService("HttpService")

-- Pieces of a practice arena that say nothing about where it is or how to get in.
local SKIP = { "Target", "Strip", "Range line", "Truss", "Hazard", "Rub rail" }
local LOW, FLOOR = 4, 6

local function round(number)
	return math.floor(number * 100 + 0.5) / 100
end

local function vector(value)
	return { round(value.X), round(value.Y), round(value.Z) }
end

local function frame(cframe)
	local numbers = { cframe:GetComponents() }
	for index, number in numbers do
		numbers[index] = round(number)
	end
	return numbers
end

local function box(model)
	local cframe, size = model:GetBoundingBox()
	return { cf = frame(cframe), size = vector(size) }
end

local function height(part)
	local cframe, size = part.CFrame, part.Size
	return math.abs(cframe.RightVector.Y) * size.X
		+ math.abs(cframe.UpVector.Y) * size.Y
		+ math.abs(cframe.LookVector.Y) * size.Z
end

local function describe(part, root)
	local path, item = {}, part
	while item ~= root do
		table.insert(path, 1, item.Name)
		item = item.Parent
	end
	local label = part:FindFirstChildWhichIsA("TextLabel", true)
	return {
		n = table.concat(path, "/"),
		c = part.ClassName,
		cf = frame(part.CFrame),
		s = vector(part.Size),
		col = part.CanCollide or nil,
		text = label and label.Text,
	}
end

local function standing(root)
	local found = {}
	for _, part in root:GetDescendants() do
		if part:IsA("BasePart") and part.Transparency < 1 then
			local tall = height(part)
			if tall > LOW and part.Position.Y - tall / 2 < FLOOR then
				table.insert(found, describe(part, root))
			end
		end
	end
	return found
end

local function named(root, names)
	local found = {}
	for _, name in names do
		local part = root:FindFirstChild(name)
		if part then
			table.insert(found, describe(part, root))
		end
	end
	return found
end

local function children(root)
	local found = {}
	for _, part in root:GetChildren() do
		if part:IsA("BasePart") and not table.find(SKIP, part.Name) then
			table.insert(found, describe(part, root))
		end
	end
	return found
end

return function(yard)
	local ring = yard.HangarRing
	local layout = {
		attributes = yard:GetAttributes(),
		pivot = frame(yard:GetPivot()),
		middle = vector(yard:GetPivot().Position),
		middleNote = "The place has no Middle attribute. src/server/Dome.luau sets it when the game starts.",
		docks = {},
		practice = {},
		airlocks = {},
		reserves = {},
		floors = {},
		stops = children(ring.TravelStops),
		elevator = { box = box(yard.Elevator), parts = children(yard.Elevator) },
		spectator = { box = box(ring.SpectatorSeats) },
	}
	for slot = 1, 32 do
		local id = string.format("%02d", slot)
		local dock = ring.Docks["Dock" .. id]
		local entry = { name = dock.Name, box = box(dock), standing = standing(dock) }
		for _, part in named(dock, { "MechSpot", "Rig", "PilotSpawn", "MechOrigin" }) do
			entry[part.n] = part
		end
		local build = dock:FindFirstChild("BuildHere", true)
		if build then
			entry.BuildHere = vector(if build:IsA("Attachment") then build.WorldPosition else build:GetPivot().Position)
		end
		table.insert(layout.docks, entry)

		local airlock = ring.Airlocks["Airlock" .. id]
		table.insert(layout.airlocks, {
			name = airlock.Name,
			box = box(airlock),
			parts = named(
				airlock,
				{ "HangarDoor", "Forcefield", "ReadyCenter", "Exit", "Platform", "Bay number", "IDPlate" }
			),
		})

		local bay = ring.Concourse["Bay" .. id]
		local floor = {}
		for _, part in bay:GetChildren() do
			if part:IsA("BasePart") then
				local isFloor = height(part) <= LOW and part.Position.Y < FLOOR
				if isFloor or part:FindFirstChildWhichIsA("TextLabel", true) then
					table.insert(floor, describe(part, bay))
				end
			end
		end
		table.insert(layout.floors, { name = bay.Name, standing = standing(bay), floor = floor })
		local reserve = bay:FindFirstChild("Reserve")
		if reserve then
			table.insert(layout.reserves, { name = bay.Name .. "/Reserve", box = box(reserve) })
		end
	end
	for _, arena in ring.PracticeArenas:GetChildren() do
		table.insert(layout.practice, {
			name = arena.Name,
			attributes = arena:GetAttributes(),
			box = box(arena),
			parts = children(arena),
		})
	end
	table.sort(layout.practice, function(one, other)
		return one.name < other.name
	end)
	return HttpService:JSONEncode(layout)
end
