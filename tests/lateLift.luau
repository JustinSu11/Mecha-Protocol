-- Runs the real lift code: a squad that comes late goes up on a lift of its own while the fight runs, far from every other
-- mech, behind a loading screen. Roblox and the world are stand-ins, and time only passes when a thread waits.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local DEPTH = 200

local function object(extra: any?): any
	local values: { [string]: any } = {}
	local value = extra or {}
	value.writes = {}
	value.SetAttribute = function(_, key, new)
		values[key] = new
		table.insert(value.writes, key)
	end
	value.GetAttribute = function(_, key)
		return values[key]
	end
	return value
end

local function part(name: string, position: any, size: any): any
	return object({
		Name = name,
		CFrame = CFrame.new(position),
		Size = size,
		Anchored = true,
		IsA = function()
			return true
		end,
		GetChildren = function()
			return {}
		end,
	})
end

local function model(name: string, children: { [string]: any }): any
	return object({
		Name = name,
		IsA = function()
			return true
		end,
		FindFirstChild = function(_, wanted)
			return children[wanted]
		end,
		GetChildren = function()
			local list = {}
			for _, child in children do
				table.insert(list, child)
			end
			return list
		end,
	})
end

-- A mech `long` studs long, somewhere in the world, or nowhere yet with `isNew`.
local function mech(position: any, long: number?, isNew: boolean?): any
	local root = { Anchored = false, Parent = true, AssemblyLinearVelocity = Vector3.zero }
	function root.FindFirstChild()
		return nil
	end
	local value = object({ Parent = if isNew then nil else "Mechs", frame = CFrame.new(position), PrimaryPart = root })
	value.GetPivot = function(self)
		return self.frame
	end
	value.GetBoundingBox = function(self)
		return self.frame
	end
	value.GetExtentsSize = function()
		return Vector3.one * (long or 100)
	end
	value.PivotTo = function(self, frame)
		self.frame = frame
	end
	value:SetAttribute("Height", 100)
	value:SetAttribute("Size", long or 100)
	return value
end

-- A new server with a hangar with a yard, three lifts, and the real code. Its match has launched, so the lifts stand in
-- the arena.
local function open(): any
	local world: any = { now = 0 }
	local modules: any = {}
	local services = {
		ReplicatedStorage = {
			Shared = {
				Arenas = require("../src/shared/Arenas"),
				MechSize = require("../src/shared/MechSize"),
			},
		},
		RunService = {
			Heartbeat = {
				Wait = function()
					coroutine.yield(0.5)
					return 0.5
				end,
			},
		},
	}
	local environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		workspace = {
			StreamingEnabled = true,
			FindFirstChild = function()
				return "Mechs"
			end,
		},
		CFrame = CFrame,
		Vector3 = Vector3,
		script = { Parent = modules },
		require = function(module)
			return module
		end,
		typeof = function(value)
			local kind = typeof(value)
			return if kind == "userdata" then roblox.typeof(value) else kind
		end,
		warn = function() end,
		task = {
			wait = function(seconds)
				coroutine.yield(seconds or 0.1)
				return seconds or 0.1
			end,
			spawn = function(run, ...)
				assert(coroutine.resume(coroutine.create(run), ...))
			end,
		},
	}
	local function load(name: string): any
		return luau.load(fs.readFile(`src/server/{name}.luau`), { environment = environment })()
	end

	modules.LiftSites = {
		find = function()
			return { CFrame.new(0, 0, 3000), CFrame.new(3000, 0, 3000), CFrame.new(-3000, 0, -3000) }, 0
		end,
	}
	local lifts = {}
	for index = 1, 3 do
		lifts[index] = {
			platform = part("Platform", Vector3.new(0, -500, 0), Vector3.new(140, 2, 140)),
			hatch = part("Hatch", Vector3.new(0, -500, 0), Vector3.new(140, 2, 140)),
			half = Vector3.new(70, 1, 70),
		}
	end
	-- This map has no walls to put around a lift.
	modules.BlastWalls = {
		build = function() end,
		move = function() end,
		clear = function() end,
		drop = function() end,
	}
	modules.Lifts = {
		take = function()
			return lifts
		end,
		place = function(_, lift, site)
			assert(not lift.hole, "The lift already stands in the arena")
			lift.hole = true
			lift.platform.CFrame, lift.hatch.CFrame = site, site * CFrame.new(0, 2, 0)
			lift.platform:SetAttribute("Home", lift.platform.CFrame)
			lift.hatch:SetAttribute("Home", lift.hatch.CFrame)
		end,
		remove = function(lift)
			lift.hole = nil
		end,
		keep = function(lift, player)
			lift.keeper = player
		end,
	}
	modules.ReadyCheck = load("ReadyCheck")
	modules.SpawnPlan = load("SpawnPlan")
	local Launch = load("ArenaLaunch")

	local places, airlocks = {}, {}
	for index = 1, 3 do
		local platform = part("Platform", Vector3.new(index * 1000, -900, 0), Vector3.new(140, 2, 140))
		places[index] = model(`Airlock{index}`, { Platform = platform })
		airlocks[`Airlock{index}`] = places[index]
	end
	local folder = model("Airlocks", airlocks)
	for _, place in places do
		place.Parent = folder
	end
	local yard = model("SoloYard", { HangarRing = model("HangarRing", { Airlocks = folder }) })
	yard:SetAttribute("LiftDepth", DEPTH)
	yard:SetAttribute("LaneSpacing", 180)
	yard.GetPivot = function()
		return CFrame.new()
	end

	-- A thread that waits, resumed by hand. `step` returns false once it has ended.
	function world.start(run: () -> ()): any
		local job: any = { thread = coroutine.create(run) }
		function job.step(): boolean
			if coroutine.status(job.thread) == "dead" then
				return false
			end
			local ok, waited = coroutine.resume(job.thread)
			assert(ok, waited)
			world.now += waited or 0
			return coroutine.status(job.thread) ~= "dead"
		end
		job.step()
		return job
	end
	function world.finish(job: any, each: (() -> ())?)
		for _ = 1, 1000 do
			if each then
				each()
			end
			if not job.step() then
				return
			end
		end
		error("It never ended")
	end
	function world.reset()
		world.finish(world.start(function()
			Launch.reset(yard)
		end))
	end
	function world.launch(): { any }
		Launch.survey(yard)
		local riders, squads = {}, {}
		for index, place in places do
			riders[index] = mech(Vector3.new(0, -900, 0), 100, true)
			squads[index] = { airlock = place, riders = { { model = riders[index] } } }
		end
		world.finish(world.start(function()
			Launch.launch(yard, squads, function() end)
		end))
		return riders
	end
	world.Launch, world.yard, world.lifts = Launch, yard, lifts
	world.reset()
	world.first = world.launch()
	return world
end

local function at(lift: any): any
	return lift.platform:GetAttribute("Home").Position
end
local function isClose(a: any, b: any): boolean
	return (a - b).Magnitude < 0.01
end
-- A mech on the ground `aside` studs from the middle of a lift.
local function beside(lift: any, aside: number, long: number?): any
	return mech(at(lift) + Vector3.new(aside, 50, 0), long)
end
-- Whether a mech stands on this lift.
local function isOn(rider: any, lift: any): boolean
	local away = rider.frame.Position - at(lift)
	return math.abs(away.X) < 70 and math.abs(away.Z) < 70
end

local function newShow(world: any): ({ string }, (state: string?) -> ())
	local shown: { string } = {}
	return shown,
		function(state: string?)
			table.insert(shown, state or "nothing")
			if state == "Launching" and world.breaks then
				error("The screen broke")
			end
		end
end

local function join(world: any, riders: { any }, others: { any }, player: any?): (any, { string }, any)
	local shown, show = newShow(world)
	local list = {}
	for index, rider in riders do
		list[index] = { model = rider, player = player }
	end
	local result: any = { done = false }
	local job = world.start(function()
		local ok, problem = pcall(world.Launch.join, world.yard, list, others, show)
		result.done, result.ok, result.problem = true, ok, problem
	end)
	return job, shown, result
end

local START = Vector3.new(0, 50, -6000)

-- `launch` brings everyone up as before.
do
	local world = open()
	assert(world.yard:GetAttribute("LiftState") == "Raised" and world.yard:GetAttribute("WeaponsEnabled") == true)
	for _, lift in world.lifts do
		assert(isClose(lift.platform.CFrame.Position, at(lift)), "A platform didn't come up")
		assert(lift.hatch.CFrame.Position.Y < at(lift).Y - DEPTH, "A lid isn't stowed")
	end
	for _, rider in world.first do
		assert(rider.Parent == "Mechs" and rider.PrimaryPart.Anchored == false)
		local isUp = false
		for _, lift in world.lifts do
			isUp = isUp or (isOn(rider, lift) and rider.frame.Position.Y > at(lift).Y)
		end
		assert(isUp, "A rider isn't on a lift in the arena")
	end
end

-- The lift farthest from every mech is taken, the squad comes up on it, and nothing that everyone sees changes.
do
	local world = open()
	local a, b, c = world.lifts[1], world.lifts[2], world.lifts[3]
	local others = { beside(a, 300), beside(b, 900), beside(c, 500) }
	local rider = mech(START)
	world.yard.writes = {}
	local began, lowered = world.now, nil
	local job, shown, result = join(world, { rider }, others)
	assert(rider.PrimaryPart.Anchored, "The rider is free while the loading screen comes")
	assert(table.concat(shown, " ") == "Loading")
	world.finish(job, function()
		assert(world.Launch.timeLeft() == nil, "The clock on everyone's screen changed")
		for _, lift in world.lifts do
			if lift.platform.CFrame.Position.Y < at(lift).Y - 1 then
				assert(lift == b, "Another lift moved")
				lowered = lowered or world.now
				if shown[#shown] == "Loading" then
					local closed = lift.hatch:GetAttribute("Home").Position
					assert(isClose(lift.hatch.CFrame.Position, closed), "The lid is open during the loading screen")
					assert(isOn(rider, lift) and rider.frame.Position.Y < at(lift).Y, "The rider isn't down there")
				end
			end
		end
	end)
	assert(result.ok, result.problem)
	assert(lowered and lowered - began >= 1, "The lift moved before the loading screen covered it")
	assert(world.now - lowered >= 3, "The loading screen only flashed")
	assert(table.concat(shown, " ") == "Loading Launching nothing", table.concat(shown, " "))
	assert(isOn(rider, b) and rider.frame.Position.Y > at(b).Y, "The rider isn't up on the farthest lift")
	assert(rider.PrimaryPart.Anchored == false and rider:GetAttribute("RisesTo") ~= nil)
	assert(isClose(b.platform.CFrame.Position, at(b)))
	assert(#world.yard.writes == 0, `The join changed {table.concat(world.yard.writes, ", ")} on the yard`)
end

-- A lift with a mech over its opening isn't taken. A mech of 330 studs reaches much farther.
do
	local world = open()
	local a, b, c = world.lifts[1], world.lifts[2], world.lifts[3]
	for _, case in { { long = 330, lift = c }, { long = 100, lift = a } } do
		local others = { beside(a, 200, case.long), beside(b, 150), beside(c, 160) }
		local rider = mech(START)
		local job, _, result = join(world, { rider }, others)
		world.finish(job)
		assert(result.ok and isOn(rider, case.lift), `With a mech of {case.long} studs it took the wrong lift`)
	end
end

-- Two joins at once take two lifts. With none left it throws, and nothing has happened to the rider.
do
	local world = open()
	local others = { beside(world.lifts[1], 0) }
	local first, second, third = mech(START), mech(START), mech(START, 100, true)
	local one, _, firstResult = join(world, { first }, others)
	local two, _, secondResult = join(world, { second }, others)
	local _, shown, thirdResult = join(world, { third }, others)
	assert(thirdResult.done and not thirdResult.ok, "A third squad got a lift")
	assert(table.concat(shown, " ") == "nothing" and third.Parent == nil and isClose(third.frame.Position, START))
	assert(third.PrimaryPart.Anchored == false)
	world.finish(one)
	world.finish(two)
	assert(firstResult.ok and secondResult.ok)
	for _, lift in world.lifts do
		assert(not (isOn(first, lift) and isOn(second, lift)), "Both squads came up on one lift")
	end
	assert(not isOn(first, world.lifts[1]) and not isOn(second, world.lifts[1]))
end

-- A failure puts everyone back and leaves the lift for the next one.
do
	local world = open()
	local others = { beside(world.lifts[1], 0), beside(world.lifts[2], 0) }
	local rider, new = mech(START), mech(START, 100, true)
	world.breaks = true
	local job, shown, result = join(world, { rider, new }, others)
	world.finish(job)
	assert(not result.ok, "A failed join ended well")
	assert(shown[#shown] == "nothing")
	assert(isClose(rider.frame.Position, START) and isClose(new.frame.Position, START), "A rider isn't back")
	assert(rider.PrimaryPart.Anchored == false and new.Parent == nil)
	local lift = world.lifts[3]
	assert(isClose(lift.platform.CFrame.Position, at(lift)), "The platform stayed down")
	assert(lift.hatch.CFrame.Position.Y < at(lift).Y - DEPTH, "The lid stayed shut")
	world.breaks = false
	local again, _, second = join(world, { rider }, others)
	world.finish(again)
	assert(second.ok and isOn(rider, lift), "The lift can't be used again")
end

-- A mech walks onto the closed lid while the screen loads. The lid stays shut, so nobody falls into the shaft.
do
	local world = open()
	local lift = world.lifts[3]
	local walker = beside(lift, 900)
	local others = { beside(world.lifts[1], 0), beside(world.lifts[2], 0), walker }
	local rider = mech(START)
	local job, shown, result = join(world, { rider }, others)
	world.finish(job, function()
		if lift.platform.CFrame.Position.Y < at(lift).Y - 1 then
			walker.frame = CFrame.new(at(lift) + Vector3.new(0, 50, 0))
			assert(isClose(lift.hatch.CFrame.Position, lift.hatch:GetAttribute("Home").Position), "The lid opened")
		end
	end)
	assert(not result.ok and shown[#shown] == "nothing", "The squad came up under another mech")
	assert(isClose(rider.frame.Position, START) and isClose(lift.platform.CFrame.Position, at(lift)))
end

-- When every rider has left during the loading screen, the empty platform comes up again and nothing is launched.
do
	local world = open()
	local rider = mech(START)
	local job, shown, result = join(world, { rider }, {})
	world.finish(job, function()
		rider.Parent = nil
	end)
	assert(result.ok, result.problem)
	assert(table.concat(shown, " ") == "Loading nothing", table.concat(shown, " "))
	for _, lift in world.lifts do
		assert(isClose(lift.platform.CFrame.Position, at(lift)), "A platform stayed down")
		assert(lift.hatch.CFrame.Position.Y < at(lift).Y - DEPTH)
	end
end

-- A device that never loads the ground doesn't hold the squad for more than 8 seconds.
do
	local world = open()
	local asked = 0
	local slow = {
		RequestStreamAroundAsync = function()
			asked += 1
			coroutine.yield()
		end,
	}
	local began = world.now
	local job, shown = join(world, { mech(START) }, {}, slow)
	while shown[#shown] == "Loading" do
		job.step()
	end
	local waited = world.now - began
	assert(waited >= 8 and waited <= 10, `Waited {waited} seconds`)
	-- Once before the mech moves and once when it is there. And the lift comes whatever the device leaves out.
	assert(asked == 2, `The arena was asked for {asked} times`)
	local isKept = false
	for _, lift in world.lifts do
		isKept = isKept or lift.keeper == slow
	end
	assert(isKept, "The device of a late player can leave out the lift under them")
	world.finish(job)
end

-- The match ends and the lifts go while a join loads or rides. It stops, and the next match can use every lift.
for _, during in { "Loading", "Launching" } do
	local world = open()
	local rider = mech(START)
	local job, shown, result = join(world, { rider }, {})
	while shown[#shown] ~= during do
		job.step()
	end
	job.step()
	world.reset()
	local positions = {}
	for index, lift in world.lifts do
		positions[index] = lift.platform.CFrame
	end
	world.finish(job)
	assert(result.ok, result.problem)
	assert(shown[#shown] == "nothing")
	assert(isClose(rider.frame.Position, START) and rider.PrimaryPart.Anchored == false, "The rider isn't back")
	assert(during == "Launching" or not table.find(shown, "Launching"), "It went on after the lifts had gone")
	for index, lift in world.lifts do
		assert(lift.platform.CFrame == positions[index], "It moved a lift that was gone")
	end
	world.launch()
	-- All three can be taken again, also the one that the stopped join had.
	local jobs = {}
	for index = 1, 3 do
		local next, _, joined = join(world, { mech(START) }, {})
		jobs[index] = { next, joined }
	end
	for _, pair in jobs do
		world.finish(pair[1])
		assert(pair[2].ok, pair[2].problem)
	end
end

print("ok: a late squad comes up on the free lift farthest from everyone, and the launch works as before")
