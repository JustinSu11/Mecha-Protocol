-- The big screens in the yard, as docs/maps/yard-look.md says: the mechs of the ten best pilots of the week take turns of 12
-- seconds, and players in a match aren't told about them. The server's real code runs, Roblox is a stand-in.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local YardShow = require("../src/shared/YardShow")

-- The strips below the screens, as on docs/screens/yard/strip.jpg.
local function says(queued: number, timeLeft: number?): string
	return table.concat(YardShow.strip(queued, timeLeft), " | ")
end
assert(says(9, 42) == "NEXT FIGHT | 0:42 | 9 PILOTS IN")
assert(says(1, 65) == "NEXT FIGHT | 1:05 | 1 PILOT IN")
assert(says(3, 0) == "NEXT FIGHT | NOW | 3 PILOTS IN")
assert(says(3, nil) == "NEXT FIGHT | SOON | 3 PILOTS IN", "The clock of a running match isn't the one of the next")
assert(says(0, 42) == "PRESS FIGHT TO PLAY")

-- The week's board, the best first. A pilot whose mech isn't stored has no build.
type Row = { rank: number, owner: number, ownerName: string, score: number, build: any }
local board: { Row } = {}
local isDown = false
local players: { { UserId: number, isOut: boolean } } = {}
local told: { [number]: { YardShow.Turn } } = {}
local tagged = 4
local loop: thread? = nil
local modules: { [string]: any } = {
	YardShow = YardShow,
	MechLayout = {
		problems = function(build)
			return if build.broken then { "It falls apart" } else {}
		end,
	},
	Docks = {
		isOutOfMatch = function(player)
			return player.isOut
		end,
	},
	Showcase = {
		board = function()
			assert(not isDown, "The data store can't be reached")
			return board
		end,
	},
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
	},
	ReplicatedStorage = { Shared = byName },
}
local made, warned = 0, 0
local server = luau.load(luau.compile(fs.readFile("src/server/YardShow.luau")), {
	debugName = "src/server/YardShow.luau",
	environment = {
		script = { Parent = byName },
		require = function(name)
			return assert(modules[name], name)
		end,
		warn = function()
			warned += 1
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
local function step()
	assert(coroutine.resume(assert(loop)))
end

tagged = 0
server.start()
assert(made == 0 and loop == nil, "A map without the screens has no show")
tagged = 4

-- Two of the first twelve can't be shown: one mech isn't stored, and one falls apart.
for rank = 1, 14 do
	table.insert(board, {
		rank = rank,
		owner = rank * 10,
		ownerName = `Pilot{rank}`,
		score = 1000 - rank,
		build = if rank == 2 then nil else { broken = rank == 5 },
	})
end
players = { { UserId = 1, isOut = true }, { UserId = 2, isOut = false } }
server.start()
for _ = 1, 10 do
	step()
end
local seen = told[1]
assert(told[2] == nil, "A player in a match is told about the yard")
local places = {}
for _, turn in seen do
	table.insert(places, turn.place)
	assert(turn.count == 10, "Only the ten best get turns")
end
assert(table.concat(places, " ") == "1 3 4 6 7 8 9 10 11 12 1", table.concat(places, " "))
assert(seen[2].name == "Pilot3" and seen[2].id == 30 and seen[2].score == 997 and seen[2].at == 2)
assert(seen[2].note == "No. 3 this week")

-- The board of a new week starts empty, and the round goes on once somebody has scored.
board = {}
step()
assert(#seen == 11, "An empty board shows somebody")
board = { { rank = 1, owner = 7, ownerName = "Moth", score = 5, build = {} } }
step()
step()
assert(#seen == 13 and seen[12].id == 7 and seen[13].id == 7 and seen[13].count == 1)

-- Without the data store nothing new comes, and nothing stops.
isDown = true
step()
assert(#seen == 13 and warned == 1)
isDown = false
step()
assert(#seen == 14)

print("ok: the ten best pilots of the week take turns on the big screens")
