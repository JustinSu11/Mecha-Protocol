--!strict
-- A gift waits in its box until it was handed out, and is never in there twice.
local GiftBox = require("../src/server/GiftBox")

local empty = assert(GiftBox.read(nil))
assert(#empty == 0)
local first = { id = "a", product = 7, from = 10123456789 }
local one = GiftBox.with(empty, first)
assert(#one == 1 and #empty == 0)
assert(#GiftBox.with(one, first) == 1, "Roblox reported a purchase twice, and the gift was sent twice")
local two = GiftBox.with(one, { id = "b", product = 8, from = 5 })
local left = GiftBox.without(two, { a = true })
assert(#left == 1 and left[1].id == "b" and #two == 2, "Emptying the box lost a gift that arrived meanwhile")
local read = assert(GiftBox.read(two))
assert(#read == 2 and read[1].from == 10123456789)
-- A box that can't be read is left alone.
local wrong: { unknown } = { "text", { "text" }, { { id = "a" } }, { { id = 5, product = 7, from = 5 } } }
for _, bad in wrong do
	assert(GiftBox.read(bad) == nil, "Read a bad gift box")
end
print("ok: adding, taking and reading gifts")
