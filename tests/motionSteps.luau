--!strict
-- The timing of the shop's animations: every step once while a page opens, then one wave every 4 seconds.
local MotionSteps = require("../src/shared/MotionSteps")

local ran: { [string]: number } = {}
local function step(name: string, at: number): MotionSteps.Step
	return {
		at = at,
		run = function()
			ran[name] = (ran[name] or 0) + 1
		end,
	}
end
local plan: MotionSteps.Plan = {
	opening = { step("first", 0), step("price", 1) },
	wave = { step("shine", 0), step("beat", 0.72) },
}

-- Plays the plan at `rate` frames a second and counts how often each step ran.
local function play(seconds: number, rate: number)
	table.clear(ran)
	for frame = 0, seconds * rate - 1 do
		for _, due in MotionSteps.due(plan, frame / rate, (frame + 1) / rate) do
			due.run()
		end
	end
end

for _, rate in { 7, 30, 60, 144 } do
	play(2, rate)
	assert(ran.first == 1 and ran.price == 1 and not ran.shine, `A wave began while the page opened, at {rate}`)
	-- Waves begin after 2.4, 6.4 and 10.4 seconds.
	play(12, rate)
	assert(ran.first == 1 and ran.price == 1, `The opening came twice at {rate} frames a second`)
	assert(ran.shine == 3 and ran.beat == 3, `{ran.shine} shines and {ran.beat} beats at {rate} frames a second`)
end
-- A long hitch runs each step at most once, instead of all the waves it missed.
table.clear(ran)
for _, due in MotionSteps.due(plan, 0, 30) do
	due.run()
end
assert(ran.first == 1 and ran.shine == 1)

-- A row below the window isn't seen, and one that is bigger than the window is, once it fills it.
assert(MotionSteps.seen(500, 200, 0, 400) == 0 and MotionSteps.seen(300, 200, 0, 400) == 0.5)
assert(MotionSteps.seen(100, 200, 0, 400) == 1 and MotionSteps.seen(-300, 1000, 0, 400) == 1)
assert(MotionSteps.seen(0, 0, 0, 400) == 0)
print("ok: opening steps, waves at any frame rate, hitches, and rows out of view")
