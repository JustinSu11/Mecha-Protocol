--!nocheck
-- Builds the new bay the way models/map/giant_bay.luau and models/map/dock.luau do in Studio, on a stand-in for the place,
-- and checks what docs/maps/giant-bay.md promises: the biggest mech, 330 studs in every direction, gets from its dock to
-- the lift without touching anything, turns around on the way, and always has ground under it.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local DockPlan = require("../src/shared/DockPlan")
local CFrame, Vector3, Instance = roblox.CFrame, roblox.Vector3, roblox.Instance

local MECH = 330
-- Distances from the middle of the arena, in studs.
local ARENA, DOOR, DOCK, WALL = 3202, 3575, 4170, 4480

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

local function build(slot: number)
	local turn = CFrame.Angles(0, math.rad((slot - 1) * 11.25), 0)
	local yard = add("Model", "SoloYard")
	local ring = add("Folder", "HangarRing", yard)
	local two = string.format("%02d", slot)
	local dock = add("Model", `Dock{two}`, add("Folder", "Docks", ring))
	local lock = add("Model", `Airlock{two}`, add("Folder", "Airlocks", ring))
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
	run("models/map/giant_bay.luau")(yard, slot, { ends = { "Left", "Right" } })
	local meshes, ids = run("models/map/dock_meshes.luau"), {}
	for name, channels in meshes do
		for channel in channels do
			ids[`{name}.{channel}`] = Instance.new("MeshPart")
		end
	end
	run("models/map/dock.luau")(dock, meshes, ids, DockPlan)
	return turn, ring, dock, lock
end

type Box = { name: string, low: Vector3, high: Vector3 }
local function boxOf(turn: CFrame, part): Box
	local frame, half = turn:Inverse() * part.CFrame, Vector3.new(0, 0, 0)
	for axis, way in { X = frame.RightVector, Y = frame.UpVector, Z = frame.LookVector } do
		local long = part.Size[axis] / 2
		half += Vector3.new(math.abs(way.X) * long, math.abs(way.Y) * long, math.abs(way.Z) * long)
	end
	return { name = part:GetFullName(), low = frame.Position - half, high = frame.Position + half }
end

for _, slot in { 1, 22 } do
	local turn, ring, dock, lock = build(slot)
	local solids: { Box } = {}
	for _, part in ring:GetDescendants() do
		if part:IsA("BasePart") and part.CanCollide then
			local frame = dock.MechSpot.CFrame:ToObjectSpace(part.CFrame)
			-- Mechs go through what belongs to a dock (src/server/Docks.luau).
			if not (part:IsDescendantOf(dock) and DockPlan.isInTheWay(frame, part.Size)) then
				table.insert(solids, boxOf(turn, part))
			end
		end
	end
	assert(#solids > 20, `Only {#solids} solid parts in bay {slot}`)

	-- Nothing stands in the room of the mech, from its dock to the end of the platform.
	local half = MECH / 2
	local turning = math.sqrt(2) * half
	for _, room in
		{
			{ "in its dock", -turning, turning, DOCK - turning, DOCK + turning },
			{ "on its way to the door", -turning, turning, DOOR, DOCK },
			{ "in the lane", -half * 2, half * 2, DOOR, DOOR + MECH + 20 },
			{ "through the door", -half - 5, half + 5, ARENA + 4, DOOR },
		}
	do
		local where, x0, x1, z0, z1 = table.unpack(room)
		for _, solid in solids do
			local isClear = solid.high.Y <= 1
				or solid.low.Y >= MECH + 5
				or solid.high.X <= x0 + 0.01
				or solid.low.X >= x1 - 0.01
				or solid.high.Z <= z0 + 0.01
				or solid.low.Z >= z1 - 0.01
			assert(isClear, `The biggest mech hits {solid.name} {where}, in bay {slot}`)
		end
	end

	-- There is ground everywhere between the wall behind the dock and the arena's side of the platform.
	for z = ARENA + 5, WALL - 5, 5 do
		for x = -180 + 1, 180 - 1, 10 do
			local isGround = false
			for _, solid in solids do
				isGround = isGround
					or (
						math.abs(solid.high.Y) < 0.05
						and x >= solid.low.X
						and x <= solid.high.X
						and z >= solid.low.Z
						and z <= solid.high.Z
					)
			end
			assert(isGround, `A hole in the floor of bay {slot} at {x}, {z}`)
		end
	end

	-- The dock stands where the mech does, and the door closes the whole doorway once every leaf is down.
	local spot = turn:Inverse() * dock.MechSpot.CFrame.Position
	assert(math.abs(spot.X) < 0.1 and math.abs(spot.Z - DOCK) < 0.1, "The mech doesn't stand in the middle of its dock")
	local leaves = {}
	for _, part in lock:GetChildren() do
		if part.Name == "HangarDoor" or part.Name == "DoorLeaf" then
			table.insert(leaves, part)
			assert(part.Size.X >= 360, "A leaf of the door is narrower than the doorway")
			assert(part.CFrame.Position.Y - part.Size.Y / 2 >= 350 - 0.01, "A leaf hangs in the open doorway")
			assert(part.CFrame.Position.Y + part.Size.Y / 2 <= 440, "A leaf sticks out of the roof")
		end
	end
	for y = 5, 345, 5 do
		local isShut = false
		for _, part in leaves do
			local drop = DockPlan.leafDrop(part:GetAttribute("Leaf") or #leaves, #leaves, part.Size.Y, 1)
			isShut = isShut or math.abs(part.CFrame.Position.Y - drop - y) <= part.Size.Y / 2
			assert(part.CFrame.Position.Y - drop - part.Size.Y / 2 >= -0.01, "A leaf goes into the floor")
		end
		assert(isShut, `The closed door has a gap at {y} studs`)
	end
end
print("ok: the biggest mech gets from its dock to the lift in the new bay, with ground under it all the way")
