--!nocheck
-- Builds the hangar the way the scripts in models/map do in Studio, on a stand-in for the place: one bay with the yard in front of
-- it, or all of it. The tests of the new hangar share it.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local DockPlan = require("../src/shared/DockPlan")
local CFrame, Vector3, Instance = roblox.CFrame, roblox.Vector3, roblox.Instance

local GiantBayKit = {}

local services = {}
for _, name in { "AssetService", "ReplicatedStorage", "ServerStorage" } do
	services[name] = Instance.new("Folder")
	services[name].Name = name
end
local function add(class: string, name: string, parent)
	local made = Instance.new(class)
	made.Name = name
	made.Parent = parent
	return made
end
add("Folder", "PartModels", services.ReplicatedStorage)

-- Lune has no positions of whole models. The place's own is the middle of the old ring.
roblox.implementMethod("Model", "GetPivot", function()
	return CFrame.new()
end)
local environment = {
	game = {
		GetService = function(_, name: string)
			return services[name]
		end,
	},
	Instance = Instance,
	CFrame = CFrame,
	Vector3 = Vector3,
	Color3 = roblox.Color3,
	Enum = roblox.Enum,
	UDim2 = roblox.UDim2,
	Font = roblox.Font,
	script = { Parent = { giant_plan = "giant_plan", look_kit = "look_kit" } },
}
local function run(path: string)
	return luau.load(fs.readFile(path), { debugName = path, environment = environment })()
end

GiantBayKit.plan = run("models/map/giant_plan.luau")
function environment.require(name: string)
	return if name == "giant_plan" then GiantBayKit.plan else run(`models/map/{name}.luau`)
end

-- What bay_look.luau or yard_look.luau makes of a list of pieces: the function that dresses a bay or the yard. Every mesh is as large
-- as the uploaded one.
function GiantBayKit.dresser(name: string, list)
	local ids = {}
	for piece, info in list.pieces do
		ids[piece] = Instance.new("MeshPart")
		ids[piece].Size = Vector3.new(table.unpack(info.size))
		-- What shows from far away goes in by number.
		if string.match(info.sheet, "^far") then
			ids[piece] = 1
		end
	end
	ids["YardFar.Color"], ids["BayMarks.Color"] = 1, 1
	for _, look in { "BayTrim", "BayFloor", "BayMarks", "BayScreens", "YardGround" } do
		ids[look] = Instance.new("SurfaceAppearance")
	end
	return run(`models/map/{name}.luau`)(list, ids)
end
GiantBayKit.services = services

-- What the scripts look for in the old hangar ring: a bay, its dock and its airlock.
local function oldRing(slots: { number })
	local yard = add("Model", "SoloYard")
	local ring = add("Model", "HangarRing", yard)
	for name, class in
		{
			Docks = "Folder",
			Airlocks = "Model",
			Concourse = "Folder",
			PracticeArenas = "Folder",
			TravelStops = "Folder",
		}
	do
		add(class, name, ring)
	end
	for _, slot in slots do
		local two = string.format("%02d", slot)
		local dock = add("Model", `Dock{two}`, ring.Docks)
		add("Folder", `Bay{two}`, ring.Concourse)
		for _, name in { "MechSpot", "MechOrigin", "Rig", "PilotSpawn" } do
			add("Part", name, dock).CFrame = CFrame.Angles(0, math.rad((slot - 1) * 11.25), 0)
				* CFrame.new(0, 0.2, 3656)
		end
		local rig = add("Folder", "PilotRig", dock)
		for _, name in { "Umbilical", "Umbilical", "Emitter" } do
			add("Part", name, rig)
		end
		add("Part", "BuildHere", add("Folder", "BuilderControls", dock))
		local lock = add("Model", `Airlock{two}`, ring.Airlocks)
		for _, name in { "Platform", "HangarDoor", "Forcefield", "ReadyCenter", "Exit" } do
			add("Part", name, lock).CanCollide = name == "Platform" or name == "HangarDoor"
		end
	end
	return yard, ring
end

local function addPractice(ring, index: number)
	add("Model", string.format("Practice%02d", index), ring.PracticeArenas)
	add("Part", `Practice arena {index}`, ring.TravelStops)
end

local meshes, ids = run("models/map/dock_meshes.luau"), {}
for name, channels in meshes do
	for channel in channels do
		ids[`{name}.{channel}`] = Instance.new("MeshPart")
	end
end
local tools = {
	bay = run("models/map/giant_bay.luau"),
	yard = run("models/map/giant_yard.luau"),
	dock = run("models/map/dock.luau"),
	station = run("models/map/station.luau"),
	meshes = meshes,
	ids = ids,
	plan = DockPlan,
}

-- The axes of a bay: x along the ring, z away from the middle of the hangar. `beside` goes that many bays along the ring.
function GiantBayKit.turn(slot: number, beside: number?): CFrame
	return CFrame.Angles(0, math.rad((slot - 1 + (beside or 0)) * 11.25), 0)
end

-- One bay with a wall at both ends, and the yard. Returns the axes of the bay, the ring of the hangar, the dock and the airlock,
-- which only marks where its mech waits in the yard.
function GiantBayKit.build(slot: number)
	local yard, ring = oldRing({ slot })
	local two = string.format("%02d", slot)
	local dock = ring.Docks[`Dock{two}`]
	tools.bay(yard, slot, { ends = { "Left", "Right" } })
	tools.yard(yard)
	tools.dock(dock, meshes, ids, DockPlan)
	tools.station(dock)
	return GiantBayKit.turn(slot), ring, dock, ring.Airlocks[`Airlock{two}`]
end

-- All 32 bays and the yard, as models/map/giant_ring.luau builds them. With `furnish`, which puts more of the old place into the
-- model, models/map/giant_outside.luau then moves that. Returns the model and each block of ground that got cleared.
function GiantBayKit.whole(furnish)
	local slots = {}
	for slot = 1, 32 do
		slots[slot] = slot
	end
	local yard, ring = oldRing(slots)
	for index = 1, 8 do
		addPractice(ring, index)
	end
	local start = furnish and furnish(yard)
	run("models/map/giant_ring.luau")(yard, tools)
	local cleared = {}
	if not furnish then
		return yard, cleared
	end
	services.Workspace = {
		Terrain = {
			FillBlock = function(_, frame: CFrame, size: Vector3)
				table.insert(cleared, { CFrame = frame, Size = size })
			end,
		},
		FindFirstChild = function()
			return start
		end,
	}
	run("models/map/giant_outside.luau")(yard)
	return yard, cleared
end

export type Box = { name: string, low: Vector3, high: Vector3, part: any }

-- Where a part is, in the axes of the bay.
function GiantBayKit.boxOf(turn: CFrame, part): Box
	local frame, half = turn:Inverse() * part.CFrame, Vector3.new(0, 0, 0)
	for axis, way in { X = frame.RightVector, Y = frame.UpVector, Z = frame.LookVector } do
		local long = part.Size[axis] / 2
		half += Vector3.new(math.abs(way.X) * long, math.abs(way.Y) * long, math.abs(way.Z) * long)
	end
	return { name = part:GetFullName(), low = frame.Position - half, high = frame.Position + half, part = part }
end

-- Whether a point of the world is in a part, for blocks and wedges.
function GiantBayKit.holds(part, point: Vector3): boolean
	local at, half = part.CFrame:PointToObjectSpace(point), part.Size / 2
	if math.max(math.abs(at.X) - half.X, math.abs(at.Y) - half.Y, math.abs(at.Z) - half.Z) > 0.01 then
		return false
	end
	-- A wedge is as high as its box at its back, and has no height at its front.
	return not part:IsA("WedgePart") or at.Y + half.Y <= (at.Z + half.Z) / part.Size.Z * part.Size.Y + 0.01
end

-- Everything solid in the hangar. Mechs go through what belongs to a dock and through the plinths of the walls
-- (src/server/Docks.luau), so `forMechs` leaves those out.
function GiantBayKit.solids(turn: CFrame, ring, dock, forMechs: boolean): { Box }
	local solids: { Box } = {}
	for _, part in ring:GetDescendants() do
		if part:IsA("BasePart") and part.CanCollide then
			local frame = dock.MechSpot.CFrame:ToObjectSpace(part.CFrame)
			local isDock = part:IsDescendantOf(dock) and DockPlan.isInTheWay(frame, part.Size)
			if not (forMechs and (isDock or part.Name == DockPlan.WALL_FOOT)) then
				table.insert(solids, GiantBayKit.boxOf(turn, part))
			end
		end
	end
	return solids
end

return GiantBayKit
