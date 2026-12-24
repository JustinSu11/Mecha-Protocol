--!strict
local Scoreboard = require("../src/shared/Scoreboard")

local rows: { Scoreboard.Row } = {
	{ squad = 1, id = 101, score = 340, dealt = 2180, alive = true, name = "You" },
	{ squad = 1, id = 102, score = 290, dealt = 1940, alive = false, name = "Danny" },
	{ squad = 2, id = 0, score = 180, dealt = 1210, alive = true, name = "Kestrel" },
	{ squad = 3, id = 0, score = 400, dealt = 640, alive = false, name = "Bolt\tGrinder" },
}

-- What the server sends is what the HUD reads, and a name can't break a line apart.
local back = Scoreboard.decode(Scoreboard.encode(rows))
assert(#back == 4, "Every fighter comes back")
assert(back[1].name == "You" and back[1].score == 340 and back[1].dealt == 2180 and back[1].alive and back[1].id == 101)
assert(not back[2].alive and back[3].id == 0)
assert(back[4].name == "Bolt Grinder", "A tab in a name turns into a space")
assert(#Scoreboard.decode("") == 0 and #Scoreboard.decode("nonsense") == 0, "Bad text shows nobody")

-- The table: highest score first.
local order = Scoreboard.sorted(back)
assert(order[1].name == "Bolt Grinder" and order[2].name == "You" and order[4].name == "Kestrel")

-- A squad's score is the sum of its fighters', and it is alive while one of its mechs works.
local squads = Scoreboard.squads(back)
assert(squads[1].squad == 1 and squads[1].score == 630 and squads[1].alive)
assert(squads[2].squad == 3 and not squads[2].alive)

-- The player finds their own squad by user id. The squad to beat is the best one still alive, because a destroyed squad
-- can't win, however high its score.
assert(Scoreboard.squadOf(back, 102) == 1 and Scoreboard.squadOf(back, 999) == nil)
local rival = assert(Scoreboard.rival(back, 1))
assert(rival.squad == 2 and rival.score == 180 and rival.alive, "A destroyed squad isn't the one to beat")
-- With every other squad out, the best of them still shows.
back[3].alive = false
local out = assert(Scoreboard.rival(back, 1))
assert(out.squad == 3 and not out.alive)
print("ok: the scoreboard shows every squad's and fighter's score")
