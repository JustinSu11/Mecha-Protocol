-- Walks bots through a hangar with the real code. The mech is a point that moves as it is told.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
-- In the hangar bots go at 60 studs a second, though their legs go at 150 in the arena.
local FRAME, SPEED, TOP_SPEED = 1 / 60, 60, 150

-- Walls that a mech can't walk through, as the lowest and highest corner.
local walls: { { any } } = {}
local function blocked(at): boolean
	for _, wall in walls do
		local low, high = wall[1], wall[2]
		if at.X > low.X and at.X < high.X and at.Z > low.Z and at.Z < high.Z then
			return true
		end
	end
	return false
end

local facing
local MechDrive = {
	forget = function() end,
	getUp = function() end,
	step = function(mech, direction, seconds, toward)
		assert(direction.Magnitude < 1.01, "Faster than the mech can go")
		facing = toward
		-- It faces the way it goes, so its thrusters come on top.
		if direction.Magnitude > 0 then
			mech.PrimaryPart.CFrame = CFrame.lookAt(Vector3.zero, direction)
		end
		local to = mech.PrimaryPart.Position + direction * (TOP_SPEED + mech:GetAttribute("PushAhead")) * seconds
		if not blocked(to) then
			mech.PrimaryPart.Position = to
		end
	end,
}
local tick
local services: { [string]: any } = {
	ReplicatedStorage = {
		Shared = {
			MechDrive = MechDrive,
			Pace = require("../src/shared/Pace"),
		},
	},
	RunService = {
		PreSimulation = {
			Connect = function(_, run)
				tick = run
			end,
		},
	},
}
local BotWalk = luau.load(fs.readFile("src/server/BotWalk.luau"), {
	environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		-- These bots only step aside. tests/botDetour.luau has the ones that go along what is in their way.
		script = {
			Parent = {
				BotBrain = require("../src/server/BotBrain"),
				Detour = {
					needed = function()
						return false
					end,
					isClear = function()
						return true
					end,
				},
			},
		},
		require = function(module)
			return module
		end,
		Vector3 = Vector3,
	},
})()

local function newMech(thrust: number?)
	return {
		Parent = "Mechs",
		PrimaryPart = {
			Position = Vector3.zero,
			CFrame = CFrame.lookAt(Vector3.zero, Vector3.new(0, 0, -1)),
			Anchored = true,
			SetNetworkOwner = function() end,
		},
		GetAttribute = function(_, name)
			return if name == "Speed" then TOP_SPEED else thrust or 0
		end,
	}
end

-- Seconds until it has parked.
local function walk(mech, goal, limit: number): number
	BotWalk.start(mech, goal)
	assert(not mech.PrimaryPart.Anchored)
	local seconds = 0
	while not mech.PrimaryPart.Anchored do
		tick(FRAME)
		seconds += FRAME
		assert(seconds < limit, `Still at {mech.PrimaryPart.Position} after {limit} seconds`)
	end
	return seconds
end

local function offBy(mech, goal): number
	local way = goal.Position - mech.PrimaryPart.Position
	return Vector3.new(way.X, 0, way.Z).Magnitude
end

-- The floor of an airlock can be higher than the dock. It ends up facing the arena.
local goal = CFrame.new(0, 12, -400) * CFrame.Angles(0, math.rad(90), 0)
local mech = newMech()
local took = walk(mech, goal, 20)
assert(offBy(mech, goal) < 5 and took > 400 / SPEED, `It took {took} seconds`)
assert((facing - goal.LookVector).Magnitude < 1e-3, "It parks facing the wrong way")

-- Thrusters fire by themselves, but a bot that has some doesn't race through the hangar.
mech = newMech(83)
local tookWithThrusters = walk(mech, goal, 20)
assert(offBy(mech, goal) < 5)
assert(math.abs(tookWithThrusters - took) < 0.2, `With thrusters it took {tookWithThrusters} seconds, not {took}`)

-- Something stands in the way, such as a crane or another mech.
walls = { { Vector3.new(-40, 0, -230), Vector3.new(40, 0, -200) } }
mech = newMech()
walk(mech, goal, 60)
assert(offBy(mech, goal) < 5)

-- A bot that gets another airlock on its way goes there instead, and one that is stopped or gone stays put.
walls = {}
mech = newMech()
BotWalk.start(mech, goal)
tick(1)
local other = CFrame.new(300, 0, 0)
walk(mech, other, 20)
assert(offBy(mech, other) < 5)
BotWalk.start(mech, goal)
BotWalk.stop(mech)
local stopped = mech.PrimaryPart.Position
tick(1)
assert(mech.PrimaryPart.Anchored and mech.PrimaryPart.Position == stopped)
BotWalk.start(mech, goal)
mech.Parent = nil
tick(1)
assert(mech.PrimaryPart.Position == stopped)
-- Two airlocks side by side have a wall between them, so a bot goes out of one door and in at the other.
walls = { { Vector3.new(60, 0, -80), Vector3.new(80, 0, 120) } }
local nextDoor = CFrame.new(140, 0, 0)
mech = newMech()
BotWalk.start(mech, nextDoor, { Vector3.new(0, 0, 168), Vector3.new(140, 0, 168) })
local farthest, seconds = 0, 0
while not mech.PrimaryPart.Anchored do
	tick(FRAME)
	seconds += FRAME
	farthest = math.max(farthest, mech.PrimaryPart.Position.Z)
	assert(not BotWalk.isLost(mech) and seconds < 20, "It can't get to the next airlock")
end
assert(offBy(mech, nextDoor) < 5 and farthest > 150, "It didn't go around through the doors")

-- One that is shut in moves back and forth, and still counts as lost after a while.
walls = {
	{ Vector3.new(-60, 0, -60), Vector3.new(60, 0, -40) },
	{ Vector3.new(-60, 0, 40), Vector3.new(60, 0, 60) },
	{ Vector3.new(-60, 0, -60), Vector3.new(-40, 0, 60) },
	{ Vector3.new(40, 0, -60), Vector3.new(60, 0, 60) },
}
mech = newMech()
BotWalk.start(mech, nextDoor, { Vector3.new(0, 0, 168) })
seconds = 0
while not BotWalk.isLost(mech) do
	tick(FRAME)
	seconds += FRAME
	assert(seconds < 12, "Nobody notices a bot that can't get out")
end
assert(seconds > 8)
BotWalk.stop(mech)
assert(not BotWalk.isLost(mech))
print("ok: bots walk to their airlock, around what is in the way, and park facing the arena")
