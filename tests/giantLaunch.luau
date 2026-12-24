--!nocheck
-- Starts a match from the new bay with the real code of src/server/ArenaLaunch.luau and the biggest mech, 330 studs in every
-- direction. The door closes behind it with everything that hangs on its leaves, nothing solid is in its way down, and it is
-- under the floor before it comes up in the arena.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local DockPlan = require("../src/shared/DockPlan")
local GiantBayKit = require("../.lune/giantBayKit")
local MechSize = require("../src/shared/MechSize")
local ReadyCheck = require("../src/server/ReadyCheck")
local SpawnPlan = require("../src/server/SpawnPlan")
local CFrame, Vector3, Instance = roblox.CFrame, roblox.Vector3, roblox.Instance

local MECH = 330
-- Where the lift comes up in the arena.
local SITE = CFrame.new(400, 12, -900)

local turn, ring, dock, lock = GiantBayKit.build(22)
local yard = ring.Parent
local function add(name: string, parent, frame: CFrame, size: Vector3)
	local made = Instance.new("Part")
	made.Name, made.Anchored, made.CFrame, made.Size = name, true, frame, size
	made.Parent = parent
	return made
end
lock.Platform.Anchored, lock.HangarDoor.Anchored = true, true
-- The modeled side of each leaf hangs under it, on its side to the hangar.
local leaves, modeled = {}, {}
for _, part in lock:GetChildren() do
	if part.Name == "HangarDoor" or part.Name == "DoorLeaf" then
		table.insert(leaves, part)
		modeled[part] = add("DoorLeafA", part, part.CFrame * CFrame.new(0, 0, 1.7), part.Size)
	end
end

local lift = Instance.new("Model")
local long = lock.Platform.Size
local arrival = {
	model = lift,
	platform = add("Platform", lift, SITE * CFrame.new(0, -3, 0), long),
	hatch = add("Hatch", lift, SITE, Vector3.new(long.X, 1, long.Z)),
	pieces = {},
	half = long / 2,
}

-- The mech stands in the middle of the platform with its feet on it.
local root = { Parent = true, Anchored = false, FindFirstChild = function() end }
local place = lock.Platform.CFrame * CFrame.new(0, long.Y / 2 + MECH / 2, 0)
local mech = { Parent = true, PrimaryPart = root }
function mech.GetPivot()
	return place
end
function mech.PivotTo(_, frame)
	place = frame
end
function mech.GetAttribute(_, name)
	return if name == "Size" then MECH else nil
end
function mech.SetAttribute() end

local modules = {
	DockPlan = DockPlan,
	MechSize = MechSize,
	ReadyCheck = ReadyCheck,
	SpawnPlan = SpawnPlan,
	LiftSites = {
		find = function()
			return { SITE }
		end,
	},
	Lifts = {
		take = function()
			return { arrival }
		end,
		remove = function() end,
		place = function() end,
	},
}
local names = setmetatable({}, {
	__index = function(_, name)
		return name
	end,
})

local solids = GiantBayKit.solids(turn, ring, dock, true)
local isShutBefore, deepest = false, 0
-- Looks at one frame of the ride.
local function look()
	for leaf, model in modeled do
		local off = (model.CFrame.Position - leaf.CFrame.Position).Magnitude
		assert(math.abs(off - 1.7) < 0.01, `The modeled side of a leaf is {off} studs from its leaf`)
	end
	local at = turn:Inverse() * place.Position
	if at.Z < GiantBayKit.plan.ARENA - 500 then
		return
	end
	local isShut = true
	for y = 0.25, 349.75, 0.5 do
		local isCovered = false
		for _, leaf in leaves do
			isCovered = isCovered or math.abs(leaf.CFrame.Position.Y - y) <= leaf.Size.Y / 2
		end
		isShut = isShut and isCovered
	end
	local sunk = MECH / 2 - at.Y
	assert(sunk < 1 or isShut, "The mech sinks while the door is still open")
	isShutBefore = isShutBefore or isShut
	deepest = math.max(deepest, sunk)
	local half = Vector3.new(MECH, MECH, MECH) / 2
	for _, solid in solids do
		if solid.part ~= lock.Platform then
			local now = if solid.part.Name == "HangarDoor" or solid.part.Name == "DoorLeaf"
				then GiantBayKit.boxOf(turn, solid.part)
				else solid
			local apart = Vector3.new(
				math.max(now.low.X - at.X - half.X, at.X - half.X - now.high.X),
				math.max(now.low.Y - at.Y - half.Y, at.Y - half.Y - now.high.Y),
				math.max(now.low.Z - at.Z - half.Z, at.Z - half.Z - now.high.Z)
			)
			local isClear = math.max(apart.X, apart.Y, apart.Z) > -0.05
			assert(isClear, `{solid.name} is in the way of the mech, {math.round(sunk)} studs down`)
		end
	end
end

local Launch = luau.load(luau.compile(fs.readFile("src/server/ArenaLaunch.luau")), {
	debugName = "ArenaLaunch",
	environment = {
		game = {
			GetService = function(_, name)
				return if name == "ReplicatedStorage"
					then { Shared = names }
					else {
						Heartbeat = {
							Wait = function()
								look()
								return 0.05
							end,
						},
					}
			end,
		},
		script = { Parent = names },
		workspace = { StreamingEnabled = false },
		require = function(name)
			return modules[name]
		end,
		CFrame = CFrame,
		Vector3 = Vector3,
		task = {
			spawn = function(action)
				action()
			end,
			wait = function() end,
		},
	},
})()

Launch.reset(yard)
Launch.survey(yard)
assert(Launch.isAboard(lock, mech), "The mech stands on the platform, but isn't counted as aboard")
-- A mech this tall that gets in while the door closes is found too, wherever its CPU sits, on the floor and in the pit.
local stood = place
for _, height in { 5, 325 } do
	place = stood + Vector3.yAxis * (height - MECH / 2)
	assert(Launch.isAboard(lock, mech) and Launch.isOver(lock, mech), `Not found with its CPU {height} studs up`)
	place -= Vector3.yAxis * 352
	assert(not Launch.isAboard(lock, mech) and Launch.isOver(lock, mech), `Not found in the pit, CPU {height} studs up`)
end
place = stood
local sweeps = 0
Launch.launch(yard, { { airlock = lock, riders = { { model = mech } } } }, function()
	sweeps += 1
end)
assert(sweeps == 2, "Nobody looks for mechs that got in late")
look()
assert(isShutBefore, "The door never closed")
assert(deepest > MECH, `The mech is only {deepest} studs down when it leaves for the arena, so its top still shows`)
local feet = place.Position - Vector3.yAxis * (MECH / 2)
local ground = arrival.platform.CFrame.Position + Vector3.yAxis * (long.Y / 2)
assert((feet - ground).Magnitude < 0.1, `The mech ends {feet - ground} from the middle of its lift in the arena`)
assert(not root.Anchored, "The mech can't move in the arena")

-- The next round finds the door open again.
Launch.reset(yard)
for leaf, model in modeled do
	assert(leaf.CFrame.Position.Y - leaf.Size.Y / 2 >= 350 - 0.01, "A leaf still hangs in the doorway after a match")
	assert(math.abs((model.CFrame.Position - leaf.CFrame.Position).Magnitude - 1.7) < 0.01)
end
print("ok: a match starts from the new bay with the biggest mech, behind a closed door")
