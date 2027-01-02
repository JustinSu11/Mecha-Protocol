-- Runs the real match loop with the real clock, ready check, pay and scores, while rivals leave during the lift ride.
-- The last squad with a working mech wins, so it must not be locked in the arena. Roblox and the world are stand-ins.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local localMatches = require("./lib/localMatches")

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

-- A server on which `count` players launch Solo and the first `leaving` of them quit while the lifts ride up.
-- `bots` squads of bots ride along, and a match needs `needed` squads.
local function play(count: number, leaving: number, bots: number, needed: number, wreckAt: number?)
	local players: { any } = {}
	local mechs: { [any]: any } = {}
	local botList: { [any]: any } = {}
	local paid: { [any]: number } = {}
	local home: { [any]: boolean } = {}
	local lifting: thread? = nil
	local published: any = nil

	local modules: any = {}
	local services = {
		ReplicatedStorage = {
			Shared = {
				Achievements = require("../src/shared/Achievements"),
				BestStat = require("../src/shared/BestStat"),
				Brackets = require("../src/shared/Brackets"),
				BuildRules = {},
				FriendBonus = require("../src/shared/FriendBonus"),
				Levels = require("../src/shared/Levels"),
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
	}
	local environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		workspace = object(),
		script = { Parent = modules },
		require = function(module)
			return module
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
					lifting = thread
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

	modules.ArenaLaunch = {
		isInYard = function()
			return false
		end,
		isAboard = function(airlock, mech)
			return mech.at == airlock
		end,
		isAtDoor = function()
			return false
		end,
		isSearching = function()
			return false
		end,
		timeLeft = function()
			return nil
		end,
		-- The ride goes on until the test says the lifts are up.
		launch = function()
			coroutine.yield()
		end,
	}
	modules.BotSquads = setmetatable({
		list = function()
			return botList
		end,
		board = function()
			local squads = {}
			for index = 1, bots do
				local mech = object({ Parent = true, Destroy = noop })
				mech:SetAttribute("Power", 2000)
				botList[mech] = { squad = 1000 + index, name = `Bot{index}` }
				table.insert(squads, { airlock = {}, mechs = { mech }, side = 1000 + index })
			end
			return squads
		end,
		ready = function()
			return bots
		end,
		arrived = function()
			return bots
		end,
	}, { __index = nothing })
	modules.Docks = setmetatable({
		piloted = function(player)
			return mechs[player]
		end,
		dock = function(player)
			mechs[player] = nil
			home[player] = true
		end,
	}, { __index = nothing })
	modules.PlayerData = setmetatable({
		get = function()
			return { xp = 0, feats = {}, builds = { {} }, selected = 1 }
		end,
		isVisiting = function()
			return false
		end,
		earn = function(player, _, xp)
			paid[player] = (paid[player] or 0) + xp
		end,
		useOvertime = function()
			return 0
		end,
		countDay = function()
			return ""
		end,
	}, {
		__index = function()
			return function()
				return {}
			end
		end,
	})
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
	modules.ArenaStorm = nothing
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
	modules.RandomItemPolicy = {
		allows = function()
			return true
		end,
	}
	modules.ServerBoosts = {
		apply = function(payout)
			return payout
		end,
	}
	modules.FriendsHere = {
		count = function()
			return 0
		end,
	}
	localMatches(modules)
	for _, name in { "BotPlan", "ReadyCheck", "Standings", "MatchClock", "Fights", "MatchPay", "Queue" } do
		modules[name] = load(name)
	end
	local Match = load("Match")

	local airlocks = {}
	for index = 1, count do
		airlocks[index] = object({
			Name = `Airlock{index}`,
			IsA = function()
				return true
			end,
		})
		players[index] = object({ UserId = index, DisplayName = `Player{index}`, Parent = true })
		local mech = object({ Parent = true, at = airlocks[index] })
		mech:SetAttribute("Power", 2000)
		mechs[players[index]] = mech
	end
	local folder = {
		GetChildren = function()
			return airlocks
		end,
	}
	local ring = {
		FindFirstChild = function()
			return folder
		end,
	}
	local yard = object({
		FindFirstChild = function()
			return ring
		end,
	})

	local server = coroutine.create(function()
		Match.run(yard, needed, "Solo")
	end)
	local function tick()
		assert(coroutine.resume(server))
	end
	local function runUntil(phase: string)
		for _ = 1, 4000 do
			tick()
			if published:GetAttribute("Phase") == phase then
				return
			end
		end
		error(`The match never reached {phase}`)
	end
	tick()
	Match.command("skip")
	runUntil("Launch")
	for _ = 1, leaving do
		local player = table.remove(players, 1)
		mechs[player], player.Parent = nil, nil
	end
	assert(lifting and coroutine.resume(lifting))
	runUntil("Fight")
	-- Three seconds into the fight. A decided one goes on for 2.5, so the winner sees the last mech explode.
	for at = 1, 12 do
		if at == wreckAt then
			mechs[players[1]] = nil
		end
		tick()
	end
	return { phase = published:GetAttribute("Phase"), players = players, paid = paid, home = home, state = published }
end

-- Three of four quit: the one left wins, gets the usual place and pay and goes home.
local match = play(4, 3, 0, 4)
local last = match.players[1]
assert(match.phase == "End", "The last player was locked in the arena")
assert(match.state:GetAttribute("Winner") == last.DisplayName and last:GetAttribute("Won") == true, "They didn't win")
-- A first match reaches level 2, which is 200 XP.
assert(match.paid[last] == 200 and match.home[last], `Paid {match.paid[last]} XP`)

-- They have won once everyone else is gone, also when one of a rival's last shells gets them a second later.
match = play(4, 3, 0, 4, 5)
last = match.players[1]
assert(match.phase == "End" and match.state:GetAttribute("Winner") == last.DisplayName, "A last shell took their win")
assert(last:GetAttribute("Won") == true and match.paid[last] == 200, `Paid {match.paid[last]} XP`)

-- With two left there is still a fight.
assert(play(4, 2, 0, 4).phase == "Fight", "A fight with two left ended")
-- Bots are rivals, so one player and one bot fight on.
assert(play(4, 3, 1, 4).phase == "Fight", "A bot didn't count as a rival")
-- A test in Studio with one squad has nobody to outlive, so it runs on.
assert(play(1, 0, 0, 1).phase == "Fight", "A one-squad test match ended at once")

print("ok: the last squad wins when its rivals leave on the lifts")
