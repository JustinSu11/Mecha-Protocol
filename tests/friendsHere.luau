--!strict
-- Counts friends on a server with the real server code, and what they add to a match's pay.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local FriendBonus = require("../src/shared/FriendBonus")

-- 10% for each friend, up to 30%, as Justin approved.
assert(FriendBonus.scrap(1600, 0) == 0 and FriendBonus.scrap(1600, 1) == 160)
assert(FriendBonus.scrap(1600, 3) == 480 and FriendBonus.scrap(1600, 9) == 480)

-- Each player's friends come from Roblox in pages of one.
local friends: { [number]: { number } } = { [1] = { 50, 2 }, [2] = { 1, 3 }, [3] = { 2 }, [4] = {} }
local joining: { (any) -> () }, leaving: { (any) -> () } = {}, {}
local function signal(list: { (any) -> () }): any
	return {
		Connect = function(_, run)
			table.insert(list, run)
		end,
	}
end
local isDown = false
local services = {
	Players = {
		PlayerAdded = signal(joining),
		PlayerRemoving = signal(leaving),
		GetPlayers = function()
			return {}
		end,
		GetFriendsAsync = function(_, id)
			if isDown then
				error("Roblox is down")
			end
			local at = 1
			local pages = { IsFinished = #friends[id] <= 1 }
			function pages.GetCurrentPage()
				return if friends[id][at] then { { Id = friends[id][at] } } else {}
			end
			function pages.AdvanceToNextPageAsync()
				at += 1
				pages.IsFinished = at >= #friends[id]
			end
			return pages
		end,
	},
	ReplicatedStorage = { Shared = { FriendBonus = FriendBonus } },
}
local FriendsHere = luau.load(fs.readFile("src/server/FriendsHere.luau"), {
	environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		require = function(module)
			return module
		end,
		warn = function() end,
	},
})()
FriendsHere.start()
local function join(id: number): any
	local values: { [string]: any } = {}
	local player = {
		UserId = id,
		SetAttribute = function(_, name, value)
			values[name] = value
		end,
		GetAttribute = function(_, name)
			return values[name]
		end,
	}
	assert(FriendsHere.count(player) == 0, "Nobody is counted before Roblox answers")
	joining[1](player)
	return player
end
local one, two, three, four = join(1), join(2), join(3), join(4)
assert(FriendsHere.count(one) == 1 and FriendsHere.count(two) == 2, "Both friends have to count")
assert(FriendsHere.count(three) == 1 and FriendsHere.count(four) == 0)
leaving[1](two)
assert(FriendsHere.count(one) == 0 and FriendsHere.count(three) == 0, "A friend who left still counts")
isDown = true
assert(FriendsHere.count(join(2)) == 0, "Without an answer from Roblox there is no bonus")
print("ok: friends on the server")
