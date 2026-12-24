--!strict
-- The builder's part list gets its cards little by little. In Studio on 2026-12-24 the screen stood still for 331 ms each
-- time the builder opened, for a player with every part: all the cards were made in that frame, though the list was
-- closed. Now a closed list makes none, an open one fills a big screen at once and gets the rest over the next frames.
local fs = require("@lune/fs")
local luau = require("@lune/luau")

local waiting: { thread } = {}
local function frame()
	local now = waiting
	waiting = {}
	for _, thread in now do
		coroutine.resume(thread)
	end
end
local CardFill = luau.load(luau.compile(fs.readFile("src/client/CardFill.luau")), {
	environment = {
		game = {
			GetService = function()
				return {
					Heartbeat = {
						Wait = function()
							table.insert(waiting, coroutine.running())
							coroutine.yield()
						end,
					},
				}
			end,
		},
		task = {
			spawn = function(run: () -> ())
				coroutine.resume(coroutine.create(run))
			end,
		},
	},
})()

local made: { [string]: boolean } = {}
local shown: { string } = {}
local isOpen, count, makes = false, 0, 0
local fill = CardFill.create(function(id: string, at: number): boolean
	shown[at] = id
	local isNew = not made[id]
	made[id] = true
	makes += if isNew then 1 else 0
	return isNew
end, function(): boolean
	return isOpen
end, function(there: number)
	count = there
end)

local all: { string } = {}
for at = 1, 700 do
	all[at] = `part {at}`
end
fill(all)
frame()
assert(makes == 0, `A closed list makes {makes} cards`)

-- The biggest screen shows 5 lines of 5 cards.
isOpen = true
fill(all)
assert(makes >= 25, `The list opens with only {makes} cards`)
assert(makes <= 40, `It makes {makes} cards in the frame it opens`)
assert(count == makes, "The pictures don't hear of the first cards")
local before, frames = makes, 0
while count < #all do
	frame()
	frames += 1
	assert(makes - before <= 20, `A frame makes {makes - before} cards`)
	assert(makes > before, "It stops before the list is full")
	before = makes
end
assert(frames <= 60, `The last card comes after {frames} frames, a second is the most`)
assert(table.concat(shown, ",") == table.concat(all, ","), "The cards aren't in the order of the list")

-- Placing a part shows the same cards again with other numbers, all in one go.
count = 0
fill(all)
assert(count == #all and makes == #all, "Cards that are there wait for later frames")

-- A search takes over from a list that is still filling, and a closed list stops.
made, makes = {}, 0
fill(all)
fill({ "part 5", "part 3" })
frame()
assert(count == 2 and shown[1] == "part 5" and shown[2] == "part 3", "The old list goes on under the search")
fill(all)
isOpen = false
before = makes
frame()
assert(makes == before, "The list goes on after it was closed")

print("cardFill: ok")
