--!strict
-- Justin approved the admins' move test on 2026-12-24: ten times to a new server and back. 9 of 10 moves into the arena
-- within 20 seconds, a fixed 6 second lift ride included, is fast enough, and over 40 is not worth it.
local MoveStats = require("../src/shared/MoveStats")

local function move(kind: "out" | "back", script: number?): MoveStats.Move
	return { kind = kind, asked = 1000, tries = 1, script = script }
end

-- A finished test where every move out took `out(i)` seconds and every move back 5.
local function test(out: (i: number) -> number): MoveStats.State
	local moves: { MoveStats.Move } = {}
	for i = 1, 10 do
		table.insert(moves, move("out", out(i)))
		table.insert(moves, move("back", 5))
	end
	return { moves = moves, stop = false }
end

-- Ten times 8 to 17 seconds, out of order.
local summary = MoveStats.summary(test(function(i)
	return 8 + (i * 3) % 10
end))
local out = assert(summary.out)
assert(out.typical == 12.5 and out.nine == 16 and out.slowest == 17, "median 12.5, 9 of 10 within 16, slowest 17")
local back = assert(summary.back)
assert(back.typical == 5 and back.nine == 5 and back.slowest == 5)
assert(summary.begun == 20 and summary.arrived == 20 and summary.again == 0)
assert(summary.inArena == 22, "16 and the 6 second lift ride")

local function verdict(out: number): string
	return MoveStats.summary(test(function()
		return out
	end)).verdict
end
assert(verdict(14) == "Fast enough", "20 seconds with the lift is still fast enough")
assert(verdict(14.1) == "Slower than hoped, still worth it")
assert(verdict(34) == "Slower than hoped, still worth it", "40 seconds with the lift is still worth it")
assert(verdict(34.1) == "Too slow")

-- A move took until the last of the things the player needs was there.
local slow = move("out", 8)
slow.save, slow.mech, slow.arena = 9, 12, 11
assert(MoveStats.time(slow) == 12)
assert(MoveStats.time(move("out", nil)) == nil, "never arrived")

-- A move that never arrived ends the test short of ten, so there is no verdict.
local short = { moves = { move("out", 8), move("back", 5), move("out", nil) }, stop = false }
short.moves[3].tries = 5
local partial = MoveStats.summary(short)
assert(partial.begun == 3 and partial.arrived == 2 and partial.again == 1)
assert(partial.inArena == nil)
assert(string.find(partial.verdict, "Not enough moves", 1, true), partial.verdict)
local nothing = MoveStats.summary({ moves = {}, stop = true })
assert(nothing.out == nil and nothing.back == nil and nothing.inArena == nil)

-- Out and back in turns, ten times. A stop still brings the player back.
local state: MoveStats.State = { moves = {}, stop = false }
for i = 1, 20 do
	local kind = assert(MoveStats.next(state))
	assert(kind == (if i % 2 == 1 then "out" else "back"))
	table.insert(state.moves, move(kind, 8))
end
assert(MoveStats.next(state) == nil, "ten round trips are the whole test")
assert(MoveStats.next({ moves = { move("out", 8) }, stop = true }) == "back", "nobody is left on the new server")
assert(MoveStats.next({ moves = { move("out", 8), move("back", 5) }, stop = true }) == nil)

-- An arrival is timed from the first ask. One that was recorded, or an old forgotten test, isn't one.
local arriving = { moves = { move("out", nil) }, stop = false }
assert(MoveStats.arrive(arriving, 13500) and arriving.moves[1].script == 12.5)
assert(not MoveStats.arrive(arriving, 14000), "already recorded")
assert(not MoveStats.arrive({ moves = {}, stop = false }, 14000))
assert(not MoveStats.arrive({ moves = { move("out", nil) }, stop = false }, 3600000), "an hour later")

-- What the device kept is read back only in the right shape.
local kept = assert(MoveStats.read({ moves = { { kind = "out", asked = 1000, tries = 2, script = 3 } }, stop = true }))
assert(kept.stop and kept.moves[1].tries == 2 and kept.moves[1].script == 3 and kept.moves[1].save == nil)
local broken: { any } = {
	"text",
	{},
	{ moves = {} },
	{ moves = "none", stop = false },
	{ moves = { 1 }, stop = false },
	{ moves = { { kind = "back", asked = 1, tries = 1 } }, stop = false },
	{ moves = { { kind = "out", tries = 1 } }, stop = false },
	{ moves = { { kind = "out", asked = 1, tries = 6 } }, stop = false },
	{ moves = { { kind = "out", asked = 1, tries = 1.5 } }, stop = false },
	{ moves = { { kind = "out", asked = 1, tries = 1, script = "soon" } }, stop = false },
	{ moves = { { kind = "out", asked = 1, tries = 1, mech = -1 } }, stop = false },
}
for index, raw in broken do
	assert(MoveStats.read(raw) == nil, `broken state {index} was read`)
end
local long = test(function()
	return 8
end)
table.insert(long.moves, move("out", 8))
assert(MoveStats.read(long) == nil, "more moves than the test has")
