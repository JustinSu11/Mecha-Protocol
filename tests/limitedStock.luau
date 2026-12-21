--!strict
-- Justin agreed to numbered limited palettes on 2026-12-21: 500 copies, one per player, numbered in the order they sell.
local LimitedStock = require("../src/shared/LimitedStock")

local function empty(): LimitedStock.Record
	local record = LimitedStock.read(nil)
	assert(record, "a palette nobody bought yet has an empty record")
	return record
end

-- Numbers follow the order of the payments, not of the purchase windows.
local record = empty()
assert(LimitedStock.hold(record, 11, 0) and LimitedStock.hold(record, 22, 0), "two players can buy at once")
assert(LimitedStock.left(record, 0) == 498, "both copies are set aside")
assert(LimitedStock.sell(record, 22) == 1 and LimitedStock.sell(record, 11) == 2, "who pays first gets #1")
assert(LimitedStock.sell(record, 22) == 1 and #record.sold == 2, "the same payment twice is one copy")
assert(not LimitedStock.hold(record, 22, 0), "one for each player")

-- Closing the window gives the copy back.
assert(LimitedStock.hold(record, 33, 0), "there are plenty left")
LimitedStock.release(record, 33)
assert(LimitedStock.left(record, 0) == 498, "a cancelled purchase uses no copy")

-- The last copy goes to one player, and nobody else can start paying.
record = empty()
for user = 1, 499 do
	assert(LimitedStock.hold(record, user, 0), "500 copies are for sale")
	LimitedStock.sell(record, user)
end
assert(LimitedStock.hold(record, 1000, 0) and not LimitedStock.hold(record, 2000, 0), "the last copy is held once")
-- A window that never reported back doesn't keep the copy for good.
assert(LimitedStock.hold(record, 2000, 24 * 3600), "a day later the copy is free again")
assert(LimitedStock.sell(record, 2000) == 500 and LimitedStock.left(record, 24 * 3600) == 0, "#500 is the last")
assert(not LimitedStock.hold(record, 3000, 24 * 3600), "sold out is sold out")

-- A record that can't be read is never written over.
assert(not LimitedStock.read("x") and not LimitedStock.read({ sold = { "a" }, holds = {} }), "bad data is refused")

print("ok: 500 numbered copies, one for each player, and none is sold twice")
