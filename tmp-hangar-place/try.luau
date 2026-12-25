-- Runs the packed plugin on a stand-in of the place, outside of Studio: build, check, undo, build again and done, and the cases in
-- which it must not touch anything. lune run tmp-hangar-place/try.luau <plugin.rbxmx>
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local task = require("@lune/task")
local Instance, CFrame, Vector3 = roblox.Instance, roblox.CFrame, roblox.Vector3
roblox.implementMethod("Model", "GetPivot", function()
	return CFrame.new()
end)

local plugin = roblox.deserializeModel(fs.readFile(process.args[1]))[1]
local function make(class: string, name: string, parent)
	local made = Instance.new(class)
	made.Name = name
	made.Parent = parent
	return made
end

local lines, listen = {}, nil
local storage, replicated = make("Folder", "ServerStorage"), make("Folder", "ReplicatedStorage")
make("Folder", "PartModels", replicated)
local root = make("Folder", "Workspace")
local hits, inTheWay = nil, {}
-- Workspace is a folder here, with the methods that a folder doesn't have.
local Workspace = setmetatable({
	Terrain = { FillBlock = function() end },
	GetAttributeChangedSignal = function()
		return {
			Connect = function(_, call)
				listen = call
			end,
		}
	end,
	Raycast = function()
		return hits
	end,
	GetPartBoundsInBox = function()
		return inTheWay
	end,
}, {
	__index = function(_, key)
		local value = (root :: any)[key]
		return if type(value) == "function"
			then function(_, ...)
				return value(root, ...)
			end
			else value
	end,
})
local broken = {}
local services = {
	Workspace = Workspace,
	ServerStorage = storage,
	ReplicatedStorage = replicated,
	RunService = {
		IsRunning = function()
			return false
		end,
	},
	AssetService = {
		CreateMeshPartAsync = nil :: any,
	},
}
local environment = {
	game = {
		PlaceId = 125952188173765,
		GetService = function(_, name)
			return assert(services[name], name)
		end,
	},
	Instance = Instance,
	CFrame = CFrame,
	Vector3 = Vector3,
	Color3 = roblox.Color3,
	Enum = roblox.Enum,
	UDim2 = roblox.UDim2,
	Font = roblox.Font,
	Content = {
		fromAssetId = function(id)
			return roblox.Content.fromUri(`rbxassetid://{id}`)
		end,
	},
	OverlapParams = {
		new = function()
			return {}
		end,
	},
	RaycastParams = {
		new = function()
			return {}
		end,
	},
	task = { wait = function() end, spawn = task.spawn, defer = task.defer },
	print = function(...)
		table.insert(lines, table.concat({ ... }, " "))
	end,
}
local HERE = setmetatable({}, {
	__index = function(_, name)
		return assert(plugin:FindFirstChild(name), name)
	end,
})
environment.script = { Parent = HERE }
local loaded = {}
function environment.require(module)
	local name = module.Name
	if not loaded[name] then
		loaded[name] = luau.load(module.Source, { debugName = name, environment = environment })()
	end
	return loaded[name]
end

-- Meshes get the size that the lists say, and a mesh ID.
local ids = environment.require(plugin.ids)
local sizes = {}
for _, name in { "bay_pieces", "yard_pieces" } do
	for piece, info in environment.require(plugin[name]).pieces do
		sizes[ids[piece]] = Vector3.new(table.unpack(info.size))
	end
end
services.AssetService.CreateMeshPartAsync = function(_, id)
	id = assert(tonumber(string.match(id.Uri, "%d+$")), "no ID")
	assert(not broken[id], "no such mesh")
	local part = Instance.new("MeshPart")
	part.Size = sizes[id] or Vector3.new(1, 1, 1)
	part.MeshId = `rbxassetid://{id}`
	return part
end

local Plan = environment.require(plugin.giant_plan)
local function place()
	root:ClearAllChildren()
	storage:ClearAllChildren()
	local yard = make("Model", "SoloYard", root)
	yard:SetAttribute("LiftDepth", 60)
	make("Folder", "Arena", yard):SetAttribute("Middle", Vector3.new(16200, 0, 0))
	for _, name in { "Perimeter", "Distant foundry", "Elevator" } do
		make("Part", "Old piece", make("Model", name, yard))
	end
	make("Part", "WalkthroughStart", root)
	local ring = make("Model", "HangarRing", yard)
	for _, name in { "Docks", "Concourse", "PracticeArenas", "TravelStops", "SpectatorSeats" } do
		make("Folder", name, ring)
	end
	make("Model", "Practice01", ring.PracticeArenas)
	make("Model", "Airlocks", ring)
	for slot = 1, 32 do
		local two = string.format("%02d", slot)
		local dock = make("Model", `Dock{two}`, ring.Docks)
		make("Folder", `Bay{two}`, ring.Concourse)
		make("Model", "Deck", dock)
		-- As in the game's place.
		local aside = table.find({ 3, 8, 11, 15, 20, 25, 28, 31 }, slot) ~= nil
		if aside then
			dock:SetAttribute("Aside", true)
		end
		for _, name in { "MechSpot", "MechOrigin", "Rig", "PilotSpawn" } do
			make("Part", name, dock).CFrame = Plan.axes(yard, slot) * CFrame.new(if aside then -210 else 0, 0.2, 3656)
		end
		local rig = make("Folder", "PilotRig", dock)
		for _, name in { "Umbilical", "Umbilical", "Emitter" } do
			make("Part", name, rig)
		end
		make("Part", "BuildHere", make("Folder", "BuilderControls", dock))
		local lock = make("Model", `Airlock{two}`, ring.Airlocks)
		for _, name in { "Platform", "HangarDoor" } do
			make("Part", name, lock)
		end
	end
	for _, part in ring:GetDescendants() do
		if part:IsA("BasePart") then
			part.Anchored = true
		end
	end
	return yard
end
-- What a place holds: every name with its count.
local function sum()
	local names = {}
	for _, parent in { root, storage } do
		for _, item in parent:GetDescendants() do
			local name = item:GetFullName()
			names[name] = (names[name] or 0) + 1
		end
	end
	return names
end
local function same(a, b)
	for name, count in a do
		assert(b[name] == count, `{name}: {b[name]} instead of {count}`)
	end
	for name in b do
		assert(a[name], `{name} is new`)
	end
end
local function run(step: string)
	table.clear(lines)
	root:SetAttribute("MechaHangar", step)
	listen()
	assert(root:GetAttribute("MechaHangar") == nil, "the signal stays set")
	return lines[#lines]
end
local function expect(step: string, start: string, part: string?)
	local said = run(step)
	assert(string.sub(said, 1, #start) == start and (not part or string.find(said, part, 1, true)), `{step}: {said}`)
	print(`ok: {step} -> {string.gsub(said, "\n", " | ")}`)
end

local main = plugin.Main.Source
luau.load(main, { debugName = "Main", environment = environment })()

-- It changes nothing if something is off.
local yard = place()
local before = sum()
yard.Arena:SetAttribute("Middle", nil)
expect("build", "HANGAR WRONG", "attribute Middle")
yard.Arena:SetAttribute("Middle", Vector3.new(9000, 0, 0))
expect("build", "HANGAR WRONG", "only 9000 studs")
yard.Arena:SetAttribute("Middle", Vector3.new(16200, 0, 0))
broken[ids["DockSpine.Primary"]] = true
expect("build", "HANGAR WRONG", "DockSpine.Primary")
table.clear(broken)
yard.HangarRing.Docks.Dock07.MechSpot.CFrame += Vector3.new(0, 0, 200)
expect("build", "HANGAR WRONG", "dock 07 is 200 studs")
yard.HangarRing.Docks.Dock07.MechSpot.CFrame -= Vector3.new(0, 0, 200)
expect("undo", "HANGAR WRONG", "no ServerStorage.HangarBefore")
expect("done", "HANGAR WRONG", "nothing was deleted")
same(before, sum())

-- There and back.
make("Folder", "HangarLeftovers", storage)
before = sum()
expect("build", "HANGAR OK")
print(table.concat(lines, "\n", 1, 4))
assert(yard:GetAttribute("LiftDepth") == 352 and yard:GetAttribute("GiantOutside"), "the attributes are missing")
expect("check", "HANGAR OK")
expect("build", "HANGAR WRONG", "earlier build")
expect("undo", "HANGAR OK")
same(before, sum())
assert(yard:GetAttribute("LiftDepth") == 60 and yard:GetAttribute("GiantOutside") == nil, "the attributes stayed")
assert(yard:GetAttribute("HangarMiddle") == nil, "HangarMiddle stayed")

-- And to the end, with what the check has to find.
expect("build", "HANGAR OK")
local lost = yard.HangarRing.Look05:GetChildren()[1]
lost.Parent = nil
expect("done", "HANGAR WRONG", "parts of the Looks: 1631")
assert(storage:FindFirstChild("HangarBefore"), "the copy is gone")
lost.Parent = yard.HangarRing.Look05
hits = {}
expect("check", "HANGAR WRONG", "old ground shows")
hits = nil
inTheWay = { yard.Elevator:GetChildren()[1] }
expect("check", "HANGAR WRONG", "Old piece")
inTheWay = {}
expect("done", "HANGAR OK")
local names = {}
for _, item in storage:GetChildren() do
	table.insert(names, `{item.Name} with {#item:GetChildren()}`)
end
assert(#names == 1 and names[1] == "HangarLeftovers with 0", table.concat(names, ", "))
print("ok: the hangar goes in, comes out again, and leaves nothing behind")
