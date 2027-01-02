-- Runs the real match loop and the real lift ride. Whoever gets into an airlock while its door closes doesn't go up,
-- so they must not be left in the pit under it. Roblox and the world are stand-ins.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local localMatches = require("./lib/localMatches")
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

-- A mech or a pilot's body somewhere in the world.
local function thing(position: any): any
	local value = object({ Parent = true, frame = CFrame.new(position) })
	value.PrimaryPart = { Anchored = false }
	value.GetPivot = function(self)
		return self.frame
	end
	value.PivotTo = function(self, frame)
		self.frame = frame
	end
	value.GetExtentsSize = function()
		return Vector3.new(60, 100, 60)
	end
	value.FindFirstChild = noop
	return value
end

local platforms, airlockList = {}, {}
local airlocks = {}
for index = 1, 3 do
	platforms[index] = part("Platform", Vector3.new(index * 1000, 0, 0), Vector3.new(140, 2, 140))
	local door = part("HangarDoor", Vector3.new(index * 1000, 70, 70), Vector3.new(136, 140, 4))
	airlockList[index] = model(`Airlock{index}`, { Platform = platforms[index], HangarDoor = door })
	airlocks[`Airlock{index}`] = airlockList[index]
end
local folder = model("Airlocks", airlocks)
local yard = model("SoloYard", { HangarRing = model("HangarRing", { Airlocks = folder }) })
folder.GetChildren = function()
	return airlockList
end
for _, airlock in airlockList do
	airlock.Parent = folder
end
yard:SetAttribute("LiftDepth", 200)
yard.GetPivot = function()
	return CFrame.new()
end
-- A spot inside an airlock, as high as a mech's middle.
local function inside(index: number, x: number): any
	return Vector3.new(index * 1000 + x, 50, 0)
end

local players: { any } = {}
local mechs: { [any]: any } = {}
local sentHome: { [any]: boolean } = {}
local published: any = nil
-- The ride pauses on every frame, so the test can move things while the door closes.
local ride: thread? = nil

local modules: any = {}
local services = {
	ReplicatedStorage = {
		Shared = {
			Achievements = require("../src/shared/Achievements"),
			Arenas = require("../src/shared/Arenas"),
			BestStat = require("../src/shared/BestStat"),
			Brackets = require("../src/shared/Brackets"),
			BuildRules = {},
			DockPlan = require("../src/shared/DockPlan"),
			FriendBonus = require("../src/shared/FriendBonus"),
			Levels = require("../src/shared/Levels"),
			MechSize = require("../src/shared/MechSize"),
			Rewards = require("../src/shared/Rewards"),
			Scoreboard = require("../src/shared/Scoreboard"),
			Teams = require("../src/shared/Teams"),
			GameConfig = require("../src/shared/GameConfig"),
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
	workspace = object(),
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
			if coroutine.status(thread) == "suspended" then
				ride = thread
			end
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
		return { CFrame.new(0, 0, 3000), CFrame.new(3000, 0, 3000), CFrame.new(-3000, 0, -3000) }, 0
	end,
}
modules.Lifts = {
	take = function()
		local lifts = {}
		for index = 1, 3 do
			lifts[index] = {
				platform = part("Platform", Vector3.new(0, 0, 3000), Vector3.new(140, 2, 140)),
				hatch = part("Hatch", Vector3.new(0, 1, 3000), Vector3.new(140, 2, 140)),
				half = Vector3.new(70, 1, 70),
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
	ready = function()
		return 0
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
		mechs[player].frame = CFrame.new(0, 50, -500)
	end,
	bringHome = function(player)
		sentHome[player] = true
		player.Character.frame = CFrame.new(0, 3, -500)
	end,
}, { __index = nothing })
modules.PlayerData = setmetatable({
	get = function()
		return { xp = 0, feats = {}, builds = { {} }, selected = 1 }
	end,
}, { __index = nothing })
modules.TryDrive = {
	isOn = function(player: any)
		return player:GetAttribute("Trying") ~= nil
	end,
}
modules.Squads = {
	of = function(player)
		return player.UserId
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
modules.ArenaRotation = nothing
modules.BlastWalls = nothing
modules.Funnels = nothing
modules.MechHealth = nothing
modules.MoveGuard = nothing
modules.Dome = {
	ceiling = function()
		return 1800
	end,
}
modules.ClanHall = nothing
modules.Showcase = nothing
modules.ServerBoosts = nothing
modules.FriendsHere = nothing
localMatches(modules)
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
		"Queue",
		"Match",
	}
do
	modules[name] = load(name)
end
local Launch, Match = modules.ArenaLaunch, modules.Match
Launch.reset(yard)
Launch.survey(yard)

-- Two players stand ready. The others are out in the hangar.
for index, name in { "Early", "Other", "Late", "Walker", "Laggard" } do
	players[index] = object({ UserId = index, DisplayName = name, Parent = true })
	mechs[players[index]] = thing(Vector3.new(0, 50, -500))
end
local early, other, late, walker, laggard = players[1], players[2], players[3], players[4], players[5]
for index, player in { early, other } do
	mechs[player].frame = CFrame.new(inside(index, 0))
	mechs[player]:SetAttribute("Power", 2000)
end
-- The walker is on foot.
mechs[walker] = nil
walker.Character = thing(Vector3.new(0, 3, -500))

local server = coroutine.create(function()
	Match.run(yard, 2, "Solo")
end)
local function tick()
	assert(coroutine.resume(server))
end
tick()
Match.command("skip")
for _ = 1, 100 do
	tick()
	if published:GetAttribute("Phase") == "Launch" then
		break
	end
end
assert(ride and published:GetAttribute("Phase") == "Launch", "The match didn't launch")

-- While the doors close, one more mech drives in and someone walks in.
mechs[late].frame = CFrame.new(inside(1, 30))
walker.Character.frame = CFrame.new(inside(2, 30))
local floor = platforms[1].CFrame.Position.Y
local function frame()
	assert(coroutine.status(ride) == "suspended" and coroutine.resume(ride))
end
while platforms[1].CFrame.Position.Y == floor do
	frame()
end
assert(sentHome[late], "A mech that drove in while the door closed rode the floor down")
assert(sentHome[walker], "A pilot who walked in while the door closed rode the floor down")
assert(not sentHome[early] and not sentHome[other], "A rider was sent home")

-- One more whose own device still showed the door open ends up in the pit.
mechs[laggard].frame = CFrame.new(inside(1, -30) - Vector3.new(0, 180, 0))
while coroutine.status(ride) == "suspended" do
	frame()
end
assert(sentHome[laggard], "A mech in the pit stayed there")
assert(not sentHome[early] and not sentHome[other], "A rider was sent home")
assert(yard:GetAttribute("LiftState") == "Raised", "The lifts didn't come up")

print("ok: nobody is left in the pit under an airlock")
