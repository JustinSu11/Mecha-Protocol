-- The launch pads in the hangar's yard, with the real match loop, ready check and lift ride. A pad is an airlock without
-- a door. Roblox and the world are stand-ins. The numbers are from the request: a mech counts once it has stood on a pad
-- nearly still for 1 second, mechs drive at 150 to 330 studs a second, and pads are 360 studs square.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local function noop() end
local nothing = setmetatable({}, {
	__index = function()
		return noop
	end,
})

local function object(extra: any?): any
	local values: { [string]: any } = {}
	local value = extra or {}
	value.SetAttribute = function(_, key, new)
		values[key] = new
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

-- A model with named children.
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

-- A mech `tall` studs high, or a pilot's body. Its pivot is in its middle.
local function thing(position: any, tall: number): any
	local value = object({ Parent = true, frame = CFrame.new(position) })
	value.PrimaryPart = { Parent = true, Anchored = false, FindFirstChild = noop }
	value.IsA = function()
		return true
	end
	value.GetPivot = function(self)
		return self.frame
	end
	value.PivotTo = function(self, frame)
		self.frame = frame
	end
	value.GetBoundingBox = function(self)
		return self.frame, Vector3.new(tall, tall, tall)
	end
	value.FindFirstChild = noop
	return value
end

local FLOOR = 0
-- Where a mech of 100 studs has its middle while it stands on the floor, and one that has fallen far down a shaft.
local UP, DOWN = 50, -150
local HOME = Vector3.new(0, UP, -3000)

-- A yard with three pads, 1,000 studs apart, and one old airlock with a door.
local function world(count: number)
	local platforms, list, named = {}, {}, {}
	for index = 1, 4 do
		platforms[index] = part("Platform", Vector3.new(index * 1000, -1, 0), Vector3.new(360, 2, 360))
		local children: { [string]: any } = { Platform = platforms[index] }
		if index == 4 then
			children.HangarDoor = part("HangarDoor", Vector3.new(4000, 175, 190), Vector3.new(360, 350, 4))
		end
		list[index] = model(`Airlock{index}`, children)
		named[`Airlock{index}`] = list[index]
	end
	local folder = model("Airlocks", named)
	folder.GetChildren = function()
		return list
	end
	for _, airlock in list do
		airlock.Parent = folder
	end
	local yard = model("SoloYard", { HangarRing = model("HangarRing", { Airlocks = folder }) })
	yard:SetAttribute("LiftDepth", 200)
	yard.GetPivot = function()
		return CFrame.new()
	end

	local players: { any } = {}
	local mechs: { [any]: any } = {}
	local others: { any } = {}
	local sentHome: { [any]: boolean } = {}
	local published: any = nil
	-- Everything that runs beside the match loop. Each pauses on every frame, so the test can move things meanwhile.
	local threads: { thread } = {}

	local modules: any = {}
	local services = {
		ReplicatedStorage = {
			Shared = {
				Achievements = require("../src/shared/Achievements"),
				Brackets = require("../src/shared/Brackets"),
				BuildRules = {},
				DockPlan = require("../src/shared/DockPlan"),
				FriendBonus = require("../src/shared/FriendBonus"),
				Levels = require("../src/shared/Levels"),
				MechSize = require("../src/shared/MechSize"),
				Rewards = require("../src/shared/Rewards"),
				Scoreboard = require("../src/shared/Scoreboard"),
			},
		},
		Players = {
			GetPlayers = function()
				return table.clone(players)
			end,
			PlayerRemoving = { Connect = noop },
		},
		RunService = {
			Heartbeat = {
				Wait = function()
					coroutine.yield()
					return 0.25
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
		workspace = object({
			FindFirstChild = function()
				return {
					GetChildren = function()
						return others
					end,
				}
			end,
		}),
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
		task = {
			wait = function(seconds)
				coroutine.yield()
				return seconds
			end,
			spawn = function(run, ...)
				local thread = coroutine.create(run)
				assert(coroutine.resume(thread, ...))
				table.insert(threads, thread)
			end,
		},
		Instance = {
			new = function()
				published = object()
				return published
			end,
		},
	}
	local function load(name: string): any
		return luau.load(fs.readFile(`src/server/{name}.luau`), { environment = environment })()
	end

	modules.LiftSites = {
		find = function()
			local sites = {}
			for index = 1, 4 do
				sites[index] = CFrame.new(index * 3000, 0, 9000)
			end
			return sites
		end,
	}
	modules.Lifts = {
		take = function()
			local lifts = {}
			for index = 1, 4 do
				lifts[index] = {
					platform = part("Platform", Vector3.new(0, 0, 9000), Vector3.new(360, 2, 360)),
					hatch = part("Hatch", Vector3.new(0, 1, 9000), Vector3.new(360, 2, 360)),
					half = Vector3.new(180, 1, 180),
				}
			end
			return lifts
		end,
		remove = noop,
		place = noop,
	}
	modules.BotSquads = setmetatable({
		list = function()
			return {}
		end,
		board = function()
			return {}
		end,
		arrived = function()
			return 0
		end,
	}, { __index = nothing })
	modules.Docks = setmetatable({
		piloted = function(player)
			return mechs[player]
		end,
		dock = function(player)
			sentHome[player] = true
			mechs[player].frame = CFrame.new(HOME)
		end,
		bringHome = function(player)
			sentHome[player] = true
			player.Character.frame = CFrame.new(HOME)
		end,
	}, { __index = nothing })
	modules.PlayerData = setmetatable({
		get = function()
			return { xp = 0, feats = {}, builds = { {} }, selected = 1 }
		end,
	}, { __index = nothing })
	-- Who is in whose squad. Everyone is alone unless the test says otherwise.
	local squadOf: { [number]: number } = {}
	modules.Squads = {
		of = function(player)
			return squadOf[player.UserId] or player.UserId
		end,
		count = function()
			return #players
		end,
		mates = function()
			return ""
		end,
		regroup = function()
			return {}
		end,
	}
	for _, name in
		{ "ArenaRotation", "Funnels", "MechHealth", "MoveGuard", "ClanHall", "Showcase", "Scavenging", "ServerBoosts" }
	do
		modules[name] = nothing
	end
	modules.FriendsHere = nothing
	for _, name in
		{
			"ReadyCheck",
			"SpawnPlan",
			"ArenaLaunch",
			"BotPlan",
			"Standings",
			"MatchClock",
			"Fights",
			"MatchPay",
			"Match",
		}
	do
		modules[name] = load(name)
	end
	modules.ArenaLaunch.reset(yard)
	modules.ArenaLaunch.survey(yard)

	for index = 1, count do
		players[index] = object({ UserId = index, DisplayName = `Player{index}`, Parent = true })
		local mech = thing(HOME, 100)
		mech:SetAttribute("Power", 2000)
		mechs[players[index]] = mech
	end
	local server = coroutine.create(function()
		-- More squads than there are players, so no countdown starts by itself.
		modules.Match.run(yard, 9, 1)
	end)
	-- One update of the server, a quarter of a second.
	local function tick(times: number?)
		for _ = 1, times or 1 do
			local ok, problem = coroutine.resume(server)
			assert(ok, problem)
		end
	end
	tick()

	local made = {
		yard = yard,
		squadOf = squadOf,
		platforms = platforms,
		players = players,
		mechs = mechs,
		others = others,
		sentHome = sentHome,
		tick = tick,
		match = modules.Match,
		state = published,
	}
	-- Puts a player's mech over an airlock, `x` and `z` from its middle.
	function made.put(player: number, airlock: number, x: number?, z: number?)
		mechs[players[player]].frame = CFrame.new(airlock * 1000 + (x or 0), UP, z or 0)
	end
	function made.isReady(player: number): boolean
		return players[player]:GetAttribute("Ready") == true
	end
	function made.isTaken(player: number): boolean
		return players[player]:GetAttribute("AirlockTaken") == true
	end
	-- One frame of the launch. Returns false once all of it is done.
	function made.frame(): boolean
		local busy = false
		for _, thread in threads do
			if coroutine.status(thread) == "suspended" then
				busy = true
				local ok, problem = coroutine.resume(thread)
				assert(ok, problem)
			end
		end
		return busy
	end
	return made
end

-- Driving across a pad at any speed never makes a squad ready: 150 and 330 studs a second are 37.5 and 82.5 an update.
for _, speed in { 150, 330 } do
	local w = world(1)
	for z = -175, 175, speed / 4 do
		w.put(1, 1, 0, z)
		w.tick()
		assert(not w.isReady(1), `A mech that drove across at {speed} counted`)
	end
end

local w = world(2)
assert(w.state:GetAttribute("LaunchPads") == true, "A player's device can't tell that the map has pads")
-- A crawl of 6 studs a second is nearly still. It counts after 1 second, not before.
for step = 0, 3 do
	w.put(1, 1, 0, step * 1.5)
	w.tick()
	assert(not w.isReady(1), `Ready after only {step / 4} seconds`)
end
w.put(1, 1, 0, 6)
w.tick()
assert(w.isReady(1), "A mech that stood a second on a pad doesn't count")
-- Turning and shuffling about on the pad keeps it.
for step = 1, 8 do
	local mech = w.mechs[w.players[1]]
	mech.frame = CFrame.new(1000 + step * 20, UP, 0) * CFrame.Angles(0, step, 0)
	w.tick()
	assert(w.isReady(1), "Moving about on the pad ended it")
end
-- A second squad that drives across the taken pad hears nothing. Once it stops there, it hears that the pad is taken.
for z = -150, 150, 75 do
	w.put(2, 1, -100, z)
	w.tick()
	assert(not w.isTaken(2) and not w.isReady(2), "Driving across a taken pad counted as stopping on it")
end
w.tick(5)
assert(w.isTaken(2) and not w.isReady(2) and w.isReady(1), "Two squads on one pad: the first one holds it")
-- Leaving ends it, and the squad that stayed gets the pad.
w.put(1, 1, 0, 300)
w.tick()
assert(not w.isReady(1) and w.isReady(2) and not w.isTaken(2), "Leaving didn't give the pad up")
-- Coming back takes another second.
w.put(1, 3)
w.tick(4)
assert(not w.isReady(1))
w.tick()
assert(w.isReady(1))

-- An old airlock with a door counts at once, also a mech that moves fast.
local old = world(1)
old.put(1, 4, 0, 300)
old.tick()
assert(not old.isReady(1))
old.put(1, 4, 0, 0)
old.tick()
assert(old.isReady(1), "An airlock with a door has to count as before")

-- A launch with one squad moves only its pad.
-- A squadmate stands on a second pad, which the squad can't hold too.
w = world(7)
w.squadOf[7] = 1
w.put(1, 1)
w.tick(6)
assert(w.isReady(1))
w.put(7, 3)
w.tick(6)
-- Another squad only crosses a pad that nobody holds. A third one has just come onto the pad that is about to drop.
w.put(2, 2)
w.match.command("start")
w.tick()
assert(w.state:GetAttribute("Phase") == "Launch", "The match didn't launch")
assert(not w.sentHome[w.players[2]], "A mech on a pad that doesn't move was sent home")
assert(not w.sentHome[w.players[7]], "A squadmate on a pad that doesn't move was sent home")
w.put(3, 1, 120)
-- A pilot on foot and the target of a first fight are there too.
local walker, target = w.players[4], thing(Vector3.new(0, 0, 0), 100)
w.mechs[walker] = nil
walker.Character = thing(HOME, 6)
table.insert(w.others, target)

local function padY(index: number): number
	return w.platforms[index].CFrame.Position.Y
end
local rider = w.mechs[w.players[1]]
local function run(until_: () -> boolean)
	for _ = 1, 400 do
		if until_() then
			return
		end
		assert(w.frame(), "The launch ended early")
		assert(padY(2) == -1 and padY(3) == -1 and padY(4) == -1, "A pad without a squad moved")
	end
	error("It never happened")
end
run(function()
	return padY(1) < -1
end)
assert(w.sentHome[w.players[3]], "A mech that came onto the pad too late rode it down")
run(function()
	return padY(1) <= -1 - 200
end)
-- While the pad is down, more fall in: a mech, a pilot on foot and the target.
w.put(5, 1)
w.mechs[w.players[5]].frame = CFrame.new(1000, DOWN, 0)
w.sentHome[walker] = nil
walker.Character.frame = CFrame.new(1000, DOWN, 50)
target.frame = CFrame.new(1050, DOWN, -50)
-- The pad starts back up.
run(function()
	return padY(1) > -1 - 200
end)
-- One more drives over the hole and drops while the pad is half way up.
run(function()
	return padY(1) > -120
end)
w.mechs[w.players[6]].frame = CFrame.new(1000, -60, 100)
run(function()
	return padY(1) >= -1
end)
assert(w.sentHome[w.players[5]] and w.sentHome[walker], "Someone was left under the pad")
assert(w.sentHome[w.players[6]], "A mech that fell in while the pad rose was left under it")
assert(target.frame.Position.Y - 50 >= FLOOR - 0.01, "A target that no player pilots was left under the pad")
assert(not w.sentHome[w.players[2]], "A mech on another pad was sent home")
while w.frame() do
end
assert(padY(1) == -1, "The pad didn't come back up")
assert(w.yard:GetAttribute("LiftState") == "Raised", "The lift didn't come up")
assert(not w.sentHome[w.players[1]] and rider.frame.Position.Z > 8000, "The rider didn't get to the arena")

print("ok: launch pads count a mech once it stops, move only when held, and are whole again after a launch")
