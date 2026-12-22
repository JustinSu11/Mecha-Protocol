--!strict
-- Plays through what players do with the real Funnels.luau and looks at what goes to Roblox. Everything around it is a
-- stand-in.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local TrackingPlan = require("../src/shared/TrackingPlan")

local clock = 0
local sent: { string } = {}
local newcomer, loaded, size = true, true, 1
local places: { [any]: string } = {}
local hosts: { [any]: any } = {}
local joining: { (any) -> () }, leaving: { (any) -> () } = {}, {}

local function signal(list: { (any) -> () }): any
	return {
		Connect = function(_, run)
			table.insert(list, run)
		end,
	}
end

local modules = {
	PlayerData = {
		isNewcomer = function()
			return newcomer
		end,
		hasLoaded = function()
			return loaded
		end,
		setPlace = function() end,
	},
	Squads = {
		of = function()
			return 1
		end,
		size = function()
			return size
		end,
		cameFor = function(player)
			return hosts[player]
		end,
	},
	Tracking = {
		newSession = function()
			return "session"
		end,
		step = function(player, funnel, step)
			table.insert(sent, `{player} {funnel} {step}`)
		end,
		event = function(player, name, value, detail)
			table.insert(sent, `{player} {name} {value or 1} {detail or ""}`)
		end,
		visit = function(player, place)
			places[player] = place
		end,
		placeOf = function(player)
			return places[player]
		end,
		start = function() end,
	},
}
local services = {
	Players = {
		PlayerAdded = signal(joining),
		PlayerRemoving = signal(leaving),
		GetPlayers = function()
			return {}
		end,
	},
	ReplicatedStorage = {
		Shared = {
			Achievements = {},
			Contracts = { DAY = 86400 },
			FirstFight = {},
			MatchRewards = {},
			TrackingPlan = TrackingPlan,
		},
	},
}
local Funnels = luau.load(fs.readFile("src/server/Funnels.luau"), {
	environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		script = { Parent = modules },
		require = function(module)
			return module
		end,
		os = {
			clock = function()
				return clock
			end,
			time = function()
				return 0
			end,
		},
	},
})()
Funnels.start("Solo")

local function count(text: string): number
	local found = 0
	for _, line in sent do
		if string.find(line, text, 1, true) then
			found += 1
		end
	end
	return found
end
local function join(player: any)
	for _, run in joining do
		run(player)
	end
end
local function leave(player: any)
	for _, run in leaving do
		run(player)
	end
end

-- Dana walks straight to an airlock. That is the only step they did, however often the server looks.
join("Dana")
Funnels.inAirlock("Dana")
Funnels.inAirlock("Dana")
assert(count("Dana NewcomerStep 1 Ready in an airlock") == 1, "A step is missing or came twice")
assert(count("Dana NewcomerStep") == 1, "It claims steps of the first fight that Dana walked past")

-- They leave after 45 seconds, from the airlock: what a first play bounce looks like.
clock = 45
places["Dana"] = "Airlock"
leave("Dana")
assert(count("Dana SessionEnd 45 New 0-60 s Airlock") == 1, table.concat(sent, "\n"))

-- Someone who gives up while their save loads never saw the game.
join("Lee")
loaded = false
clock = 60
leave("Lee")
assert(count("Lee SessionEnd 15 Unknown 0-60 s Loading") == 1, "Giving up while loading looks like playing")
loaded, newcomer = true, false

-- In Solo two friends are in two squads. A match with both in it is a match together.
hosts["Kim"] = "Sam"
join("Sam")
join("Kim")
Funnels.screen("Sam", "Invite")
Funnels.launched({ Sam = 1 })
assert(count("PlayedWithFriend") == 0, "Sam went up alone")
Funnels.launched({ Sam = 1, Kim = 2 })
assert(count("Sam PlayedWithFriend") == 1 and count("Kim PlayedWithFriend") == 1)
assert(count("Sam Social Played a match together") == 1, "The Social funnel can't be finished in Solo")
-- In Duo only squadmates play together.
size = 2
Funnels.launched({ Sam = 1, Kim = 2 })
assert(count("PlayedWithFriend") == 2, "Friends in two squads of a Duo match are enemies")
Funnels.launched({ Sam = 1, Kim = 1 })
assert(count("PlayedWithFriend") == 4)

print("ok: what players do reaches Roblox as it happened")
