--!strict
local Standings = require("../src/server/Standings")

assert(Standings.winner({}) == nil, "Nobody survived")
assert(Standings.winner({ { squad = "A", score = 0 } }) == "A", "The last squad wins without a score")
assert(Standings.winner({ { squad = "A", score = 10 }, { squad = "B", score = 900 } }) == "B")
assert(Standings.winner({ { squad = "A", score = 0 }, { squad = "B", score = 0 } }) == nil, "Hiding isn't a win")
local late = { { squad = "A", score = 5 }, { squad = "B", score = 5 }, { squad = "C", score = 6 } }
assert(Standings.winner(late) == "C", "A tie below the top doesn't matter")
print("ok: last squad, highest score, ties and no survivors")
