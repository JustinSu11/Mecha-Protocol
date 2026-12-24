-- The big screens in the yard, as docs/maps/yard-look.md says: every mech that is out in the yard gets a turn of 12 seconds,
-- docked ones only while nobody is out, and players in a match neither get turns nor are told about them. The server's real
-- code runs, Roblox is a stand-in.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local Vector3 = require("@lune/roblox").Vector3
local YardShow = require("../src/shared/YardShow")

-- Everyone gets one turn before anyone gets a second one, whoever comes and goes meanwhile.
local ids = { 30, -1, 7 }
local id, at = YardShow.next(ids, nil)
assert(id == -1 and at == 1)
id, at = YardShow.next(ids, id)
assert(id == 7 and at == 2)
id, at = YardShow.next({ 30, 12, -1 }, id)
assert(id == 12 and at == 2, "Someone new after the last one is next")
id, at = YardShow.next({ 30, -1 }, id)
assert(id == 30 and at == 2, "The turns go on when the last one left")
assert(YardShow.next({ 30, -1 }, 30) == -1)
assert(YardShow.next({ 5 }, 5) == 5, "Alone, they stay")
assert(YardShow.next({}, 5) == nil)

-- The strips below the screens, as on docs/screens/yard/strip.jpg.
local function says(queued: number, timeLeft: number?): string
	return table.concat(YardShow.strip(queued, timeLeft), " | ")
end
assert(says(9, 42) == "NEXT FIGHT | 0:42 | 9 PILOTS IN")
assert(says(1, 65) == "NEXT FIGHT | 1:05 | 1 PILOT IN")
assert(says(3, 0) == "NEXT FIGHT | NOW | 3 PILOTS IN")
assert(says(3, nil) == "NEXT FIGHT | SOON | 3 PILOTS IN", "The clock of a running match isn't the one of the next")
assert(says(0, 42) == "PRESS FIGHT TO PLAY")

type Fake = { UserId: number, DisplayName: string, where: string, broken: boolean?, look: string? }
local players: { Fake } = {}
local told: { [number]: { any } } = {}
local tagged = 4
local loop: thread? = nil
local modules: { [string]: any } = {
	BuildRules = {},
	YardShow = YardShow,
	Looks = {
		worn = function(extras)
			return extras.look
		end,
		painted = function(build, look)
			return { whose = build.whose, look = look }
		end,
	},
	MechLayout = {
		problems = function(build)
			return if build.broken then { "It falls apart" } else {}
		end,
	},
	Docks = {
		isDocked = function(player)
			return player.where == "dock"
		end,
		isOutOfMatch = function(player)
			return player.where ~= "match"
		end,
		-- Everyone lives in the bay with the number of their ID.
		homeOf = function(player)
			return Vector3.new(player.UserId * 100, 0, 0)
		end,
	},
	PlayerData = {
		get = function(player)
			return { extras = { look = player.look } }
		end,
	},
}
local function find(user: number): Fake?
	for _, player in players do
		if player.UserId == user then
			return player
		end
	end
	return nil
end
modules.PilotFiles = {
	of = function(user)
		local player = find(user)
		return player
			and {
				id = user,
				name = player.DisplayName,
				title = "Scrapper",
				sheet = { level = 14 },
				build = { whose = user, broken = player.broken },
			}
	end,
}
local byName = setmetatable({}, {
	__index = function(_, name)
		return name
	end,
})
local services: { [string]: any } = {
	CollectionService = {
		GetTagged = function(_, tag)
			assert(tag == "StageScreen")
			return table.create(tagged, {})
		end,
	},
	Players = {
		GetPlayers = function()
			return players
		end,
		GetPlayerByUserId = function(_, user)
			return find(user)
		end,
	},
	ReplicatedStorage = { Shared = byName },
}
local made = 0
local server = luau.load(luau.compile(fs.readFile("src/server/YardShow.luau")), {
	debugName = "src/server/YardShow.luau",
	environment = {
		script = { Parent = byName },
		require = function(name)
			return assert(modules[name], name)
		end,
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		Instance = {
			new = function()
				made += 1
				return {
					FireClient = function(_, player, turn)
						told[player.UserId] = told[player.UserId] or {}
						table.insert(told[player.UserId], turn)
					end,
				}
			end,
		},
		task = {
			spawn = function(run)
				loop = coroutine.create(run)
				assert(coroutine.resume(loop :: thread))
			end,
			wait = function(seconds)
				assert(seconds == 12, `A turn takes {seconds} seconds`)
				coroutine.yield()
			end,
		},
	},
})()

local docks = {}
for number = 1, 32 do
	table.insert(docks, {
		Name = string.format("Dock%02d", number),
		IsA = function()
			return true
		end,
		GetPivot = function()
			return { Position = Vector3.new(number * 100, 0, 3) }
		end,
	})
end
local function folder(children: { [string]: any }): any
	return {
		FindFirstChild = function(_, name)
			return children[name]
		end,
		GetChildren = function()
			return docks
		end,
	}
end
local yard = folder({ HangarRing = folder({ Docks = folder({}) }) })

tagged = 0
server.start(yard)
assert(made == 0 and loop == nil, "A map without the screens has no show")
tagged = 4

players = {
	{ UserId = 9, DisplayName = "RustyKate", where = "yard", look = "Gold" },
	{ UserId = 3, DisplayName = "Gridlock", where = "yard" },
	{ UserId = 5, DisplayName = "Moth", where = "dock" },
	{ UserId = 7, DisplayName = "Nine Volt", where = "match" },
}
server.start(yard)
local function step()
	assert(coroutine.resume(assert(loop)))
end
step()
step()
local seen = told[5]
assert(#seen == 3 and #told[9] == 3 and #told[3] == 3, "Everybody in the hangar is told about each turn")
assert(told[7] == nil, "A player in a match is told about the yard")
assert(seen[1].id == 3 and seen[2].id == 9 and seen[3].id == 3, "The two mechs in the yard take turns")
assert(seen[2].name == "RustyKate" and seen[2].level == 14 and seen[2].note == "Scrapper")
assert(seen[2].isOut and seen[2].bay == 9 and seen[2].at == 2 and seen[2].count == 2)
assert(seen[2].build.look == "Gold", "A mech shows without the look its pilot wears")
assert(seen[1].build.look == nil)

-- With nobody out in the yard, the docked mechs take turns, and one that can't be built is left out.
players[1].where, players[2].where = "dock", "match"
step()
assert(seen[4].id == 5 and seen[4].count == 2 and not seen[4].isOut)
players[1].broken = true
step()
assert(#seen == 4)
step()
assert(#seen == 5 and seen[5].id == 5)

-- An empty hangar goes on without errors.
players = {}
step()

print("ok: the mechs in the yard take turns on the big screens")
