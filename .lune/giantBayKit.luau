--!nocheck
-- Builds a bay of the hangar the way models/map/giant_bay.luau and models/map/dock.luau do in Studio, on a stand-in for the
-- place. tests/giantBay.luau, tests/giantCamera.luau and tests/giantLaunch.luau share it.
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

-- Lune has no positions of whole models. The place's own is the middle of the arena.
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
}
local function run(path: string)
	return luau.load(fs.readFile(path), { debugName = path, environment = environment })()
end

-- Returns which way the bay is turned, the ring of the hangar, the dock and the airlock. With `practice`, the bay has a way
-- into a practice arena on that side, "Left" or "Right", and the arena stands behind it.
function GiantBayKit.build(slot: number, practice: string?)
	local turn = CFrame.Angles(0, math.rad((slot - 1) * 11.25), 0)
	local yard = add("Model", "SoloYard")
	local ring = add("Model", "HangarRing", yard)
	local two = string.format("%02d", slot)
	local dock = add("Model", `Dock{two}`, add("Folder", "Docks", ring))
	local lock = add("Model", `Airlock{two}`, add("Model", "Airlocks", ring))
	add("Folder", `Bay{two}`, add("Folder", "Concourse", ring))
	for _, name in { "MechSpot", "MechOrigin", "Rig", "PilotSpawn" } do
		add("Part", name, dock).CFrame = turn * CFrame.new(0, 0.2, 3656)
	end
	local rig = add("Folder", "PilotRig", dock)
	for _, name in { "Umbilical", "Umbilical", "Emitter" } do
		add("Part", name, rig)
	end
	add("Part", "BuildHere", add("Folder", "BuilderControls", dock))
	for _, name in { "Platform", "HangarDoor", "Forcefield", "ReadyCenter", "Exit" } do
		add("Part", name, lock).CanCollide = name == "Platform" or name == "HangarDoor"
	end
	run("models/map/giant_bay.luau")(yard, slot, { ends = { "Left", "Right" }, practice = practice })
	if practice then
		local arena = add("Model", "Practice01", add("Folder", "PracticeArenas", ring))
		add("Part", "Zone", arena)
		add("Part", "Practice arena 1", add("Folder", "TravelStops", ring))
		run("models/map/giant_practice.luau")(yard, if practice == "Right" then slot else slot - 1, "Practice01")
	end
	local meshes, ids = run("models/map/dock_meshes.luau"), {}
	for name, channels in meshes do
		for channel in channels do
			ids[`{name}.{channel}`] = Instance.new("MeshPart")
		end
	end
	run("models/map/dock.luau")(dock, meshes, ids, DockPlan, { practice = practice })
	return turn, ring, dock, lock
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

-- Everything solid in the bay. Mechs go through what belongs to a dock (src/server/Docks.luau), so `forMechs` leaves that out.
function GiantBayKit.solids(turn: CFrame, ring, dock, forMechs: boolean): { Box }
	local solids: { Box } = {}
	for _, part in ring:GetDescendants() do
		if part:IsA("BasePart") and part.CanCollide then
			local frame = dock.MechSpot.CFrame:ToObjectSpace(part.CFrame)
			if not (forMechs and part:IsDescendantOf(dock) and DockPlan.isInTheWay(frame, part.Size)) then
				table.insert(solids, GiantBayKit.boxOf(turn, part))
			end
		end
	end
	return solids
end

return GiantBayKit
