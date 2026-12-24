--!strict
-- The admin panel lists who is here and who left in the last hour. Nobody is in both. Runs the real AdminTools.
local fs = require("@lune/fs")
local luau = require("@lune/luau")

local here: { [number]: any } = {}
local leaving: any = nil
local services: { [string]: any } = {
	Players = {
		GetPlayers = function()
			local players = {}
			for _, player in here do
				table.insert(players, player)
			end
			return players
		end,
		GetPlayerByUserId = function(_, id: number)
			return here[id]
		end,
		PlayerRemoving = {
			Connect = function(_, run)
				leaving = run
			end,
		},
	},
	ReplicatedStorage = { Shared = { AdminActions = "none", Levels = "none" } },
}
local modules: { [string]: any } = {
	Docks = {
		piloted = function()
			return nil
		end,
	},
	PlayerData = {
		get = function()
			return nil
		end,
	},
}
local AdminTools = luau.load(fs.readFile("src/server/AdminTools.luau"), {
	environment = {
		game = {
			GetService = function(_, name: string)
				return services[name] or {}
			end,
		},
		Instance = {
			new = function()
				return {}
			end,
		},
		script = {
			Parent = setmetatable({}, {
				__index = function(_, name: string)
					return modules[name] or {}
				end,
			}),
		},
		require = function(module: any)
			return module
		end,
		task = { spawn = function() end },
		warn = function() end,
	},
})()
AdminTools.start()

local function listed(): (number, number)
	local inServer, gone = 0, 0
	for _, entry in AdminTools.players().data do
		if entry.left then
			gone += 1
		else
			inServer += 1
		end
	end
	return inServer, gone
end

here[7] = { UserId = 7, Name = "Danny" }
assert(select(1, listed()) == 1)
local danny = here[7]
here[7] = nil
leaving(danny)
local inServer, gone = listed()
assert(inServer == 0 and gone == 1, "Someone who left isn't listed as gone")

here[7] = { UserId = 7, Name = "Danny" }
inServer, gone = listed()
assert(inServer == 1 and gone == 0, `Back again, listed {inServer} times here and {gone} times as gone`)

print("ok: the admin panel lists each player once")
