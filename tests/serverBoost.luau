--!strict
-- Justin approved server-wide Scrap and XP boosts on 2026-12-21. The plan he was shown: twice the match rewards for
-- everyone in the server for 30 minutes, buying again adds 30 minutes, and looted Scrap is never boosted.
local ServerBoost = require("../src/shared/ServerBoost")

local NOW = 1_000_000
local HALF_HOUR = 30 * 60

-- A first purchase lasts 30 minutes.
assert(ServerBoost.extend(nil, NOW) == NOW + HALF_HOUR, "A boost should last 30 minutes")
-- Buying again while it is on adds 30 minutes to the time left.
assert(ServerBoost.extend(NOW + 600, NOW) == NOW + 600 + HALF_HOUR, "Buying again should add 30 minutes")
-- A boost that ran out starts over from now.
assert(ServerBoost.extend(NOW - 5, NOW) == NOW + HALF_HOUR, "An old boost shouldn't count")

-- Twice the match rewards while on, and the normal rewards once it ended.
local pay = { scrap = 1600, xp = 200 }
local both = ServerBoost.apply(pay, { Scrap = NOW + 10, XP = NOW + 10 }, NOW)
assert(both.scrap == 3200 and both.xp == 400, "Both boosts should double their reward")
local scrapOnly = ServerBoost.apply(pay, { Scrap = NOW + 10, XP = NOW - 10 }, NOW)
assert(scrapOnly.scrap == 3200 and scrapOnly.xp == 200, "Only the boost that is on should count")
local none = ServerBoost.apply(pay, {}, NOW)
assert(none.scrap == 1600 and none.xp == 200, "No boost should pay the normal rewards")

assert(ServerBoost.left(NOW + 90.5, NOW) == 90, "Time left should be whole seconds")
assert(ServerBoost.left(NOW - 3, NOW) == 0, "Time left should never be negative")

-- A boost that came along from another server and one of this server: the player gets the later end, never the sum.
assert(ServerBoost.later(NOW + 60, NOW + 90) == NOW + 90, "The player's own boost should count when it ends later")
assert(ServerBoost.later(NOW + 90, NOW + 60) == NOW + 90, "The server's boost should count when it ends later")
assert(ServerBoost.later(nil, NOW + 60) == NOW + 60, "A boost they brought should count on its own")
assert(ServerBoost.later(NOW + 60, nil) == NOW + 60, "The server's boost should count on its own")
assert(ServerBoost.later(nil, nil) == nil and ServerBoost.later("soon", true) == nil, "Only numbers are end times")

print("serverBoost: ok")
