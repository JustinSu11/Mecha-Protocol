--!strict
-- Justin asked on 2026-12-21 for an admin panel with tester tools and moderation. The server reads every request
-- from a client with these rules, so nothing out of range or of the wrong type gets through.
local AdminActions = require("../src/shared/AdminActions")

local JUSTIN = 238398814

local function ok(raw: { [string]: any }): boolean
	return AdminActions.read(raw) ~= nil
end

-- Giving: a real part or crate, a whole count of at least 1 and at most the cap for its kind.
assert(ok({ action = "give", target = JUSTIN, kind = "Part", id = "JunkCannon", count = 1 }))
assert(ok({ action = "give", target = JUSTIN, kind = "Crate", id = "Kingpin", count = 100 }))
assert(ok({ action = "give", target = JUSTIN, kind = "Scrap", count = 10000000 }))
assert(not ok({ action = "give", target = JUSTIN, kind = "Part", id = "NoSuchPart", count = 1 }), "a made-up part")
assert(not ok({ action = "give", target = JUSTIN, kind = "Crate", id = "Kingpin", count = 101 }), "over the cap")
assert(not ok({ action = "give", target = JUSTIN, kind = "Scrap", count = 0 }), "nothing")
assert(not ok({ action = "give", target = JUSTIN, kind = "Scrap", count = -5 }), "taking away")
assert(not ok({ action = "give", target = JUSTIN, kind = "Scrap", count = 1.5 }), "a fraction")
assert(not ok({ action = "give", target = JUSTIN, kind = "Robux", count = 1 }), "a kind that doesn't exist")
assert(not ok({ action = "give", target = 0, kind = "Scrap", count = 1 }), "nobody")
assert(not ok({ action = "give", target = "Conbano01", kind = "Scrap", count = 1 }), "a name, not an ID")

-- Moderation needs a reason the player sees, and a ban only lasts 1 day, 7 days or forever.
assert(ok({ action = "kick", target = JUSTIN, reason = "Testing" }))
assert(not ok({ action = "kick", target = JUSTIN, reason = "   " }), "an empty reason")
assert(not ok({ action = "kick", target = JUSTIN, reason = string.rep("a", 201) }), "a reason too long")
assert(ok({ action = "ban", target = JUSTIN, days = 7, reason = "Exploiting" }))
assert(ok({ action = "ban", target = JUSTIN, days = -1, reason = "Exploiting" }))
assert(not ok({ action = "ban", target = JUSTIN, days = 3, reason = "Exploiting" }), "a length not on the panel")
-- Someone who left is banned by their username, the way Roblox spells them.
assert(ok({ action = "ban", target = "HexWalker", days = 1, reason = "Teaming" }))
assert(not ok({ action = "ban", target = "Hex Walker", days = 1, reason = "Teaming" }), "a space in a username")
assert(not ok({ action = "ban", target = "ab", days = 1, reason = "Teaming" }), "a username too short")
assert(AdminActions.banSeconds(1) == 86400 and AdminActions.banSeconds(7) == 604800)
assert(AdminActions.banSeconds(-1) == -1, "forever is -1 for Roblox")

-- The match and the server.
assert(ok({ action = "match", step = "start" }) and ok({ action = "match", step = "end" }))
assert(not ok({ action = "match", step = "pause" }))
assert(ok({ action = "bots", squads = 0 }) and ok({ action = "bots", squads = 8 }))
assert(not ok({ action = "bots", squads = 9 }), "too many bots")
assert(ok({ action = "announce", text = "Patch test in 5 minutes", everywhere = false }))
assert(not ok({ action = "announce", text = "Hi" }), "where it goes is missing")
assert(ok({ action = "god", target = JUSTIN, on = true }))
assert(not ok({ action = "god", target = JUSTIN, on = "yes" }))
-- The test of moving between servers: out to a new one, back, and load the arena.
for _, step in { "out", "back", "arena" } do
	assert(ok({ action = "move", step = step }), step)
end
assert(not ok({ action = "move", step = "there" }), "a step that doesn't exist")
assert(not ok({ action = "move" }), "which step is missing")
assert(ok({ action = "shutdown" }) and ok({ action = "refill" }) and ok({ action = "newPlayer" }))
assert(not ok({ action = "deleteEverything" }))
assert(AdminActions.read("give") == nil and AdminActions.read(nil) == nil)

-- Under ADD BOTS stands what is set now. On 2026-12-24 it still said that bots follow the bracket after they were added.
local untouched = AdminActions.botsLine(nil)
assert(string.find(untouched, "bracket", 1, true), "Doesn't say that the bracket decides while no admin has")
for _, squads in { 0, 1, 2 } do
	local line = AdminActions.botsLine(squads)
	assert(not string.find(line, "bracket", 1, true), `Still says that the bracket decides after an admin set {squads}`)
	assert(squads == 0 or string.find(line, tostring(squads), 1, true), `Doesn't say that {squads} squads join`)
end
