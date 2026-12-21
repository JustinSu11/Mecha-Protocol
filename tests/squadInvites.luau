--!strict
-- The rules of a squad invite: one at a time, a minute to answer, and a no is a no for five minutes.
local SquadInvites = require("../src/server/SquadInvites")

local book: SquadInvites.Book<string> = { open = {}, quiet = {} }
local ends, problem = SquadInvites.ask(book, "host", "guest", 100)
assert(ends == 160 and problem == nil, "A minute to answer")
ends, problem = SquadInvites.ask(book, "host", "guest", 130)
assert(ends == nil and problem ~= nil, "Not twice while the first one is open")
assert(SquadInvites.ask(book, "other", "guest", 130) == 190, "Someone else can still ask")

-- Nobody joins without having been invited, and an invite works once and only one way round.
assert(not SquadInvites.answer(book, "guest", "host", true, 140), "The host wasn't invited")
assert(not SquadInvites.answer(book, "stranger", "guest", true, 140))
assert(SquadInvites.answer(book, "host", "guest", true, 140))
assert(not SquadInvites.answer(book, "host", "guest", true, 141), "It was used up")

-- Too late, and then the host may ask again.
assert(not SquadInvites.answer(book, "other", "guest", true, 190), "It ran out")
assert(SquadInvites.ask(book, "other", "guest", 191) == 251)

-- After a no, five minutes of quiet from that host only.
assert(SquadInvites.answer(book, "other", "guest", false, 200))
assert(SquadInvites.ask(book, "other", "guest", 499) == nil)
assert(SquadInvites.ask(book, "host", "guest", 499) == 559)
assert(SquadInvites.ask(book, "other", "guest", 500) == 560)

-- Someone who left takes their invites along, sent and received.
SquadInvites.forget(book, "other")
assert(not SquadInvites.answer(book, "other", "guest", true, 510))
SquadInvites.forget(book, "guest")
assert(not SquadInvites.answer(book, "host", "guest", true, 510))

print("Squad invites are right")
