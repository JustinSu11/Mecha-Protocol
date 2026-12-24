--!strict
-- A cheater who makes up clan actions must not grow the server's memory. Runs the real Clan remote.
local Clans = require("../src/shared/Clans")
local fs = require("@lune/fs")
local luau = require("@lune/luau")

local now = 0
local ask: any = nil
local services: { [string]: any } = {
	Players = { PlayerRemoving = { Connect = function() end } },
	ReplicatedStorage = { Shared = { Clans = Clans } },
}
local Clan = luau.load(fs.readFile("src/server/Remotes/Clan.luau"), {
	environment = {
		game = {
			GetService = function(_, name: string)
				return services[name]
			end,
		},
		Instance = {
			new = function()
				ask = {}
				return ask
			end,
		},
		script = { Parent = { Parent = { ClanHall = {}, Funnels = {} } } },
		require = function(module: any)
			return module
		end,
		os = {
			clock = function()
				return now
			end,
		},
		warn = function() end,
	},
})()
Clan.start()

local player = { UserId = 1 }
local before = gcinfo()
-- 100 MB of names, one every second.
for number = 1, 1000 do
	now += 1
	local worked = ask.OnServerInvoke(player, string.rep("x", 100000) .. number)
	assert(worked == false, "A made-up action worked")
end
local grown = gcinfo() - before
assert(grown < 40000, `Made-up actions kept {grown // 1000} MB`)

print("ok: made-up clan actions are not remembered")
