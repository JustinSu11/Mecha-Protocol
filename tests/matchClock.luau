--!strict
-- The match clock. Justin decided on 2026-12-24 that a FIGHT button queues players, in place of getting ready.
local Clock = require("../src/server/MatchClock")

local function counts(queued: number, alive: number?, launched: boolean?, all: number?): Clock.Counts
	return { all = all or 32, queued = queued, needed = 4, bots = 12, alive = alive or 0, launched = launched == true }
end

-- Steps in quarter seconds, like the server, until the phase changes. Returns the phase and seconds taken.
local function untilChange(state: Clock.State, now: Clock.Counts, limit: number): (string?, number)
	for tick = 1, limit * 4 do
		local phase = Clock.step(state, 0.25, now)
		if phase then
			return phase, tick / 4
		end
	end
	return nil, limit
end

-- Nobody queued: the break has no clock, however long it lasts.
local state = Clock.new()
assert(untilChange(state, counts(0), 1000) == nil and state.phase == "Break" and state.timeLeft == 0)

-- The match starts 20 seconds after the first squad queued.
Clock.step(state, 0.25, counts(1))
assert(state.timeLeft == 20, `The first squad queued and the clock says {state.timeLeft}`)
local phase, took = untilChange(state, counts(1), 60)
assert(phase == "Launch" and took == 20, `The match started after {took} seconds`)

-- More people queueing never makes it longer.
state = Clock.new()
Clock.step(state, 0.25, counts(1))
untilChange(state, counts(1), 12)
Clock.step(state, 0, counts(20))
assert(state.timeLeft == 8)

-- Once every squad is queued it is 5 seconds, also when another squad joins the server after that.
Clock.step(state, 0, counts(32))
assert(state.timeLeft == 5)
Clock.step(state, 0, counts(32, 0, false, 33))
assert(state.timeLeft == 5, "A newcomer made the wait longer")
state = Clock.new()
Clock.step(state, 0, counts(1, 0, false, 1))
assert(state.timeLeft == 5, "A lone player waits longer than 5 seconds")
phase, took = untilChange(state, counts(1, 0, false, 1), 60)
assert(phase == "Launch" and took == 5)

-- Everyone leaves the queue: the clock stops, and the next one gets the whole 20 seconds.
state = Clock.new()
untilChange(state, counts(3), 15)
Clock.step(state, 0.25, counts(0))
assert(state.timeLeft == 0 and state.phase == "Break")
assert(untilChange(state, counts(0), 100) == nil, "A match started with nobody queued")
Clock.step(state, 0.25, counts(1))
assert(state.timeLeft == 20)

-- A match with too few squads waits at zero.
state = Clock.new()
local alone: Clock.Counts = { all = 8, queued = 1, needed = 4, alive = 0, launched = false }
assert(untilChange(state, alone, 100) == nil and state.timeLeft == 0)
alone.bots = 3
assert(Clock.step(state, 0.25, alone) == "Launch")

-- The launch waits while the arena still looks for places for its lifts, without the clock starting over.
local quick: Clock.Counts = { all = 1, queued = 1, bots = 3, needed = 4, alive = 0, launched = false, searching = true }
state = Clock.new()
assert(untilChange(state, quick, 60) == nil and state.phase == "Break" and state.timeLeft == 0)
quick.searching = false
assert(Clock.step(state, 0.25, quick) == "Launch", "The match has to start as soon as the lifts have places")

-- The launch waits for the platforms, then the fight ends with one squad left.
assert(untilChange(state, counts(0, 8), 60) == nil and state.timeLeft == 0)
assert(Clock.step(state, 0.25, counts(0, 8, true)) == "Fight")
assert(untilChange(state, counts(0, 2), 300) == nil)
-- For 2.5 seconds the winner sees the last mech explode. Before, their own mech was gone in the same moment (seen in Studio
-- on 2026-12-25).
phase, took = untilChange(state, counts(0, 1), 60)
assert(phase == "End" and took == 2.5, `The fight went on for {took} seconds after it was decided`)
-- The results last 10 seconds. Then the break has no clock until somebody queues.
phase, took = untilChange(state, counts(0), 60)
assert(phase == "Break" and took == 10 and state.timeLeft == 0)

-- They end at once when everyone from the match is queued again.
local back = counts(1)
back.again = true
state = { phase = "End", timeLeft = 10, counting = false, contested = false }
assert(Clock.step(state, 0.25, back) == "Break", "Players who queued again still wait for the results")
Clock.step(state, 0.25, back)
assert(state.timeLeft == 20)

-- A fight nobody wins stops after 6 minutes.
state = { phase = "Launch", timeLeft = 0, counting = false, contested = false }
Clock.step(state, 0.25, counts(0, 8, true))
phase, took = untilChange(state, counts(0, 8), 1000)
assert(phase == "End" and took == 360)

-- With nobody left there is nothing to see. A squad that arrives late goes on with the fight.
state = { phase = "Fight", timeLeft = 100, counting = false, contested = true }
assert(Clock.step(state, 0.25, counts(0, 1)) == nil and state.decided)
assert(Clock.step(state, 0.25, counts(0, 0)) == "End" and not state.decided)
-- The last player sees for 4 seconds who destroyed their mech, and has the results for their 10 seconds after that. The
-- match ends up to half a second after the mech is gone, and the results must not count down from 11.
phase, took = untilChange(state, counts(0), 60)
assert(phase == "Break" and took >= 13.5 and took < 13.75, `The results were over after {took} seconds`)
state = { phase = "Fight", timeLeft = 100, counting = false, contested = true }
untilChange(state, counts(0, 1), 2)
assert(Clock.step(state, 0.25, counts(0, 2)) == nil and not state.decided)
assert(untilChange(state, counts(0, 2), 60) == nil)

-- A one-squad test match doesn't end the moment it starts.
state = { phase = "Launch", timeLeft = 0, counting = false, contested = false }
Clock.step(state, 0.25, counts(0, 1, true))
assert(untilChange(state, counts(0, 1), 60) == nil)
assert(Clock.step(state, 0.25, counts(0, 0)) == "End")

-- Every rival left while the lifts rode up. The last squad has won, and isn't locked in the arena until the timer ends.
state = { phase = "Launch", timeLeft = 0, counting = false, contested = false }
local left = counts(0, 1, true)
left.boarded = 4
assert(Clock.step(state, 0.25, left) == "Fight")
phase, took = untilChange(state, left, 60)
assert(phase == "End" and took == 2.5, "The last squad was locked in the arena")

-- A failed launch goes back to the break, and whoever is queued gets the 20 seconds again.
state = { phase = "Launch", timeLeft = 3, counting = false, contested = false }
Clock.restart(state)
assert(state.phase == "Break" and state.timeLeft == 0)
Clock.step(state, 0.25, counts(1))
assert(state.timeLeft == 20)
print("ok: no clock without a queue, 20 and 5 seconds, launch, fight and results")

-- Justin asked on 2026-12-21 for admin buttons to skip the break and to end a fight.
local skipped = Clock.new()
assert(Clock.skip(skipped), "There was a break to skip")
assert(Clock.step(skipped, 0.25, counts(1)) == "Launch", "With someone queued, a skipped break launches")
-- With a queue the server leaves the last 3 seconds, so players still get into their mechs. It never makes the wait longer.
local queuedUp = Clock.new()
Clock.step(queuedUp, 0, counts(1))
Clock.skip(queuedUp, 3)
assert(queuedUp.timeLeft == 3)
assert(select(2, untilChange(queuedUp, counts(1), 60)) == 3)
Clock.step(queuedUp, 0, counts(1))
local short = Clock.new()
Clock.step(short, 0, counts(1))
untilChange(short, counts(1), 19)
Clock.skip(short, 3)
assert(short.timeLeft == 1, "Skipping made the wait longer")
local empty = Clock.new()
Clock.skip(empty)
assert(Clock.step(empty, 0.25, counts(0)) == nil and empty.timeLeft == 0, "Bots alone started a match")
assert(not Clock.skip(skipped), "There is no break to skip during a launch")
assert(not Clock.finish(skipped), "There is no fight to end during a launch")
Clock.step(skipped, 0.25, counts(8, 8, true))
assert(skipped.phase == "Fight")
assert(Clock.finish(skipped), "There was a fight to end")
assert(Clock.step(skipped, 0.25, counts(8, 8)) == "End", "An admin ends the fight, with its scores and pay")
