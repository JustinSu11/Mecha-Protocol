--!nocheck
-- Starts a match from a launch pad in the yard with the real code of src/server/ArenaLaunch.luau and the biggest mech, 330 studs
-- in every direction. A pad has no door. Nothing solid is in the mech's way down, it is under the floor before it comes up in the
-- arena, and its pad comes back up, because the others still drive around the yard.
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
lock.Platform.Anchored = true
-- The modeled top of the pad hangs under its platform.
local pad = lock.Platform.CFrame
local deck = add("LaunchDeck", lock.Platform, pad * CFrame.new(0, 3.2, 0), Vector3.new(360, 0.4, 360))
deck.CanCollide = false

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
local deepest = 0
-- Looks at one frame of the ride.
local function look()
	local off = (deck.CFrame.Position - lock.Platform.CFrame.Position).Magnitude
	assert(math.abs(off - 3.2) < 0.01, `The modeled top of the pad is {off} studs from it`)
	local at = turn:Inverse() * place.Position
	if at.Magnitude > 5900 then
		return
	end
	local sunk = MECH / 2 - at.Y
	deepest = math.max(deepest, sunk)
	local half = Vector3.new(MECH, MECH, MECH) / 2
	for _, solid in solids do
		if solid.part ~= lock.Platform then
			local apart = Vector3.new(
				math.max(solid.low.X - at.X - half.X, at.X - half.X - solid.high.X),
				math.max(solid.low.Y - at.Y - half.Y, at.Y - half.Y - solid.high.Y),
				math.max(solid.low.Z - at.Z - half.Z, at.Z - half.Z - solid.high.Z)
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
		workspace = {
			StreamingEnabled = false,
			-- No other mech falls into the shaft.
			FindFirstChild = function() end,
		},
		require = function(name)
			return modules[name]
		end,
		CFrame = CFrame,
		Vector3 = Vector3,
		task = {
			spawn = function(action, ...)
				action(...)
			end,
			wait = function() end,
		},
	},
})()

Launch.reset(yard)
Launch.survey(yard)
assert(Launch.isAboard(lock, mech), "The mech stands on the platform, but isn't counted as aboard")
-- A mech this tall that gets on while the pad goes down is found too, wherever its CPU sits, on the floor and in the pit.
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
assert(sweeps >= 2, "Nobody looks for mechs that got on late")
assert(deepest > MECH, `The mech is only {deepest} studs down when it leaves for the arena, so its top still shows`)
local feet = place.Position - Vector3.yAxis * (MECH / 2)
local ground = arrival.platform.CFrame.Position + Vector3.yAxis * (long.Y / 2)
assert((feet - ground).Magnitude < 0.1, `The mech ends {feet - ground} from the middle of its lift in the arena`)
assert(not root.Anchored, "The mech can't move in the arena")

-- The pad closes its hole again as soon as its mechs are gone, and the next round finds it there.
local function isBack(): boolean
	return (lock.Platform.CFrame.Position - pad.Position).Magnitude < 0.01
end
assert(isBack(), "The pad left a hole in the yard")
Launch.reset(yard)
assert(isBack(), "The pad isn't back for the next match")
print("ok: a match starts from a pad in the yard with the biggest mech, and the pad comes back up")
