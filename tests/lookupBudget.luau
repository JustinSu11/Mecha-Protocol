--!strict
-- Looking up other pilots reads the data stores, and saving and joining need the same reads. So one player can't use
-- them up, while someone who looks around as usual is always answered. Runs the real Stats and Tablet remotes with the
-- real PilotFiles and Showcase.
local Archive = require("../src/shared/Archive")
local BuildRules = require("../src/shared/BuildRules")
local MechLayout = require("../src/shared/MechLayout")
local WeeklyRewards = require("../src/shared/WeeklyRewards")
local fs = require("@lune/fs")
local luau = require("@lune/luau")

local now = 100
-- How often the data stores were read, and how many reads Roblox says the server still has.
local reads, budget = 0, 100
local board: { { key: string, value: number } } = {}

local store = {
	GetAsync = function()
		reads += 1
		return nil
	end,
}
local signal = { Connect = function() end }
local player = { UserId = 1, DisplayName = "Pilot1" }
local services: { [string]: any } = {
	DataStoreService = {
		GetDataStore = function()
			return store
		end,
		GetOrderedDataStore = function()
			return {
				GetSortedAsync = function()
					return {
						GetCurrentPage = function()
							return board
						end,
					}
				end,
			}
		end,
		GetRequestBudgetForRequestType = function(_, kind: string)
			assert(kind == "StandardRead", "Saves and joins read with the standard read budget")
			return budget
		end,
	},
	Players = {
		PlayerRemoving = signal,
		GetPlayers = function()
			return { player }
		end,
		GetPlayerByUserId = function(_, id: number): any
			return if id == player.UserId then player else nil
		end,
		GetNameFromUserIdAsync = function(_, id: number)
			return `Pilot{id}`
		end,
	},
}

local modules: { [string]: any } = {
	Archive = Archive,
	BuildRules = BuildRules,
	MechLayout = MechLayout,
	WeeklyRewards = WeeklyRewards,
	PilotStats = {},
	PlayerData = {
		get = function()
			return {}
		end,
		-- Most IDs belong to nobody who ever played.
		peek = function()
			reads += 1
			return nil
		end,
	},
}
local names: { [string]: string } = {
	Archive = "Archive",
	BuildRules = "BuildRules",
	MechLayout = "MechLayout",
	PilotStats = "PilotStats",
	WeeklyRewards = "WeeklyRewards",
	PilotFiles = "PilotFiles",
	PlayerData = "PlayerData",
	Showcase = "Showcase",
	LookupBudget = "LookupBudget",
}
services.ReplicatedStorage = { Shared = names }

local remotes: { [string]: any } = {}
local function load(path: string): any
	return luau.load(fs.readFile(path), {
		environment = {
			game = {
				GetService = function(_, name: string)
					return services[name] or {}
				end,
			},
			script = { Parent = setmetatable({ Parent = names }, { __index = names }) },
			require = function(name: string)
				return modules[name]
			end,
			Instance = {
				new = function()
					local made: any = {}
					return setmetatable(made, {
						__newindex = function(_, key: string, value: any)
							if key == "Name" then
								remotes[value] = made
							end
							rawset(made, key, value)
						end,
					})
				end,
			},
			Enum = { DataStoreRequestType = { StandardRead = "StandardRead" } },
			os = {
				clock = function()
					return now
				end,
				time = os.time,
			},
			warn = print,
		},
	})()
end

if fs.isFile("src/server/LookupBudget.luau") then
	modules.LookupBudget = load("src/server/LookupBudget.luau")
end
modules.PilotFiles = load("src/server/PilotFiles.luau")
modules.Showcase = load("src/server/Showcase.luau")
load("src/server/Remotes/Stats.luau").start()
load("src/server/Remotes/Tablet.luau").start()

local function stats(id: number): (boolean, any)
	return remotes.Stats.OnServerInvoke(player, "pilot", id)
end
local function uploads(id: number): (boolean, any)
	return remotes.Tablet.OnServerInvoke(player, "uploads", id)
end

-- Someone who looks around: a pilot's file or uploads every 6 seconds.
for id = 100, 111 do
	now += 6
	local _, answer = stats(id)
	assert(answer == "Their stats aren't there yet", `Looking around was refused: {answer}`)
	now += 6
	local worked = uploads(id)
	assert(worked, "Looking at uploads was refused")
end

-- A client that asks for someone new as often as it can, for a minute. Roblox gives a server with one player 100 reads a
-- minute, and the saves need them.
now += 120
reads = 0
local id = 1000
for _ = 1, 120 do
	now += 0.5
	id += 1
	stats(id)
	uploads(id + 5000)
end
assert(reads <= 30, `One player used {reads} reads in a minute`)

-- What was looked up before is still answered, also "never played", and costs nothing.
reads = 0
now += 1
local _, answer = stats(111)
assert(answer == "Their stats aren't there yet", `A remembered pilot was refused: {answer}`)
now += 1
assert(uploads(111), "Remembered uploads were refused")
assert(reads == 0, `Remembered answers read the store {reads} times`)

-- When the server's reads run low, nobody's lookup takes what saves and joins need.
now += 120
budget = 10
reads = 0
local worked = stats(9001)
assert(not worked, "A lookup went ahead with 10 reads left")
now += 1
assert(not uploads(9002), "A lookup of uploads went ahead with 10 reads left")
assert(reads == 0, `Lookups read the store {reads} times with the budget low`)
-- One's own uploads and the leaderboard don't count as looking someone up.
budget = 100
now += 120
for n = 1, 60 do
	now += 1
	stats(20000 + n)
end
now += 1
assert(uploads(1), "One's own uploads were refused")
board = { { key = "555", value = 10 } }
now += 1
local seen, rows = remotes.Tablet.OnServerInvoke(player, "board")
assert(seen and #rows == 1, "The leaderboard was held back")

print("Lookup budget tests passed")
