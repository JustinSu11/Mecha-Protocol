-- The big screens in the yard, as docs/maps/yard-look.md says: the three top performers of the lobby take turns of 12 seconds,
-- by their stats, and players in a match neither get turns nor are told about them. While a fight is on, they show its scores.
-- The server's real code runs, Roblox is a stand-in.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local PilotStats = require("../src/shared/PilotStats")
local Scoreboard = require("../src/shared/Scoreboard")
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
assert(table.concat(YardShow.fightStrip(192, 14), " | ") == "FIGHT ON | 3:12 | 14 MECHS LEFT")
assert(table.concat(YardShow.fightStrip(5, 1), " | ") == "FIGHT ON | 0:05 | 1 MECH LEFT")

-- The live scores, as on docs/screens/yard/scores.jpg: five squads, the best first, and a destroyed squad keeps its place.
local function row(squad: number, name: string, score: number, alive: boolean): Scoreboard.Row
	return { squad = squad, id = 0, score = score, dealt = 0, alive = alive, name = name }
end
local scores = YardShow.scores({
	row(4, "Old Harrow", 390, false),
	row(6, "Last", 20, true),
	row(1, "RustyKate", 400, false),
	row(3, "Tin Saint", 200, true),
	row(2, "Gridlock", 515, true),
	row(1, "Bolt", 240, true),
	row(5, "Nine Volt", 275, true),
	row(3, "Moth", 230, true),
})
local listed = {}
for _, score in scores do
	table.insert(listed, `{score.place} {score.names} {score.score} {score.alive}`)
end
assert(
	table.concat(listed, ", ")
		== "1 RustyKate + Bolt 640 true, 2 Gridlock 515 true, 3 Tin Saint + Moth 430 true, 4 Old Harrow 390 false, 5 Nine Volt 275 true",
	table.concat(listed, ", ")
)
assert(scores[1].share == 1 and math.abs(scores[5].share - 275 / 640) < 1e-9, "The lines don't fit the scores")
assert(YardShow.scores({ row(1, "RustyKate", 0, true) })[1].share == 0, "A line before anybody has scored")
assert(#YardShow.scores({}) == 0)
-- Sixteen names don't fit in a row, so a team has a number.
assert(YardShow.scores({ row(2001, "A", 5, true), row(2001, "B", 5, true) })[1].names == "Team 1")

local function line(id: number, fights: number, kills: number, deaths: number): PilotStats.Line
	local sheet: PilotStats.Sheet = {
		level = 1,
		fights = fights,
		wins = 38,
		kills = kills,
		guns = 0,
		rams = 0,
		blades = 0,
		fists = 0,
		giants = 0,
		deaths = deaths,
		damage = 0,
	}
	return { id = id, name = `Pilot{id}`, sheet = sheet, power = 0 }
end
local function order(lines: { PilotStats.Line }): string
	local ids = {}
	for _, one in YardShow.ranked(lines) do
		table.insert(ids, one.id)
	end
	return table.concat(ids, " ")
end
-- K/D counts, not how long somebody has played. Never having died counts as one death.
assert(order({ line(1, 200, 300, 200), line(2, 20, 60, 20), line(3, 9, 4, 0) }) == "3 2 1")
assert(
	order({ line(1, 10, 20, 10), line(2, 40, 80, 40) }) == "2 1",
	"With the same K/D, more mechs destroyed is better"
)
assert(order({ line(1, 1, 3, 0), line(2, 5, 5, 5) }) == "2 1", "One lucky fight beats a pilot with five")
assert(order({ line(1, 50, 0, 50), line(2, 1, 1, 9) }) == "2", "Nobody gets up there without destroying a mech")
local notes = YardShow.notes(line(1, 60, 412, 105).sheet)
-- Every line of a pilot shrinks until it fits. Cut off with dots, nobody could read the numbers (seen on 2026-12-25).
assert(not string.find(fs.readFile("src/client/YardScreens.luau"), "TextTruncate"), "A screen cuts off a pilot's stats")
assert(notes[1] == "K/D 3.9   WINS 38" and notes[2] == "MECHS DESTROYED 412", table.concat(notes, " | "))

type Fake = { UserId: number, inMatch: boolean?, broken: boolean?, look: string?, line: PilotStats.Line }
local players: { Fake } = {}
local told: { [number]: { any } } = {}
local tagged = 4
local loop: thread? = nil
local checked = 0
local modules: { [string]: any } = {
	BuildRules = {},
	PilotStats = PilotStats,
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
			checked += 1
			return if build.broken then { "It falls apart" } else {}
		end,
	},
	Docks = {
		isOutOfMatch = function(player)
			return not player.inMatch
		end,
	},
	PilotFiles = {
		here = function()
			local lines = {}
			for _, player in players do
				table.insert(lines, player.line)
			end
			return lines
		end,
	},
	PlayerData = {
		get = function(player)
			local build = { whose = player.UserId, broken = player.broken }
			return { extras = { look = player.look }, builds = { {}, build }, selected = 2 }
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
						table.insert(told[player.UserId], turn or "nobody")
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

local function add(id: number, kills: number): Fake
	local player: Fake = { UserId = id, line = line(id, 10, kills, 10) }
	table.insert(players, player)
	return player
end

tagged = 0
server.start()
assert(made == 0 and loop == nil, "A map without the screens has no show")
tagged = 4

add(1, 10)
add(2, 50).look = "Gold"
add(3, 40).broken = true
add(4, 90).inMatch = true
add(5, 30)
add(6, 20)
add(7, 0)
server.start()
for _ = 1, 3 do
	step()
end
local seen = told[7]
assert(told[4] == nil, "A player in a match is told about the yard")
assert(#seen == 4 and #told[1] == 4, "Everybody in the lobby is told about each turn")
local shown = {}
for _, turn in seen do
	table.insert(shown, `{turn.id}:{turn.place}/{turn.count}`)
	assert(turn.build.whose == turn.id, "Somebody else's mech")
end
assert(table.concat(shown, " ") == "2:1/3 5:2/3 6:3/3 2:1/3", table.concat(shown, " "))
assert(seen[1].build.look == "Gold", "A mech shows without the look its pilot wears")
assert(seen[2].build.look == nil and seen[2].name == "Pilot5")
-- Working out a big mech takes a while, so it only happens for those who could be shown.
assert(checked == 4 * 4, `{checked} mechs were worked out in 4 turns`)

-- Everyone who was good enough leaves, and then everyone.
players = { players[7] }
step()
assert(seen[5] == "nobody", "Someone who left stays on the screens")
players = {}
step()

print("ok: the lobby's top performers take turns on the big screens")
