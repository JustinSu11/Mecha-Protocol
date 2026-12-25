--!strict
-- The match cycle from docs/DESIGN.md as pure rules: break, launch, fight and end.
-- The server feeds in time and squad counts, so Lune can test it without Roblox.
local Clock = {}

export type Phase = "Break" | "Launch" | "Fight" | "End"
-- What an admin can do to the clock from the panel.
export type Step = "start" | "skip" | "end"
-- `counting` is whether the break has a clock, which it only has while somebody is queued.
export type State = { phase: Phase, timeLeft: number, counting: boolean, contested: boolean }
-- `all` counts the squads on the server, and `queued` those of them that wait for the next match. `bots` are the squads of bots
-- that would join them. `boarded` counts the squads that went up, bots too, and `alive` those that still have a working mech.
-- `again` is whether everyone of the last match who is still here is queued again.
-- While `searching`, the arena still looks for places for its lifts, so a launch has to wait.
export type Counts = {
	all: number,
	queued: number,
	bots: number?,
	needed: number,
	alive: number,
	boarded: number?,
	launched: boolean,
	again: boolean?,
	searching: boolean?,
}

-- Seconds. A match starts this long after the first squad queued at most, and sooner once every squad is queued.
local LONGEST_WAIT, ALL_QUEUED = 20, 5
local LENGTHS: { [Phase]: number } = {
	Break = 0,
	Launch = 15,
	Fight = 360,
	End = 10,
}

local function enter(state: State, phase: Phase): Phase
	state.phase = phase
	state.timeLeft = LENGTHS[phase]
	state.counting = false
	return phase
end

function Clock.new(): State
	return { phase = "Break", timeLeft = 0, counting = false, contested = false }
end

-- Starts a new break from any phase, such as after a launch that failed.
function Clock.restart(state: State)
	enter(state, "Break")
end

-- An admin ends the break now. The next step launches, if anyone is queued. Returns whether there was a break to skip.
function Clock.skip(state: State): boolean
	if state.phase == "Break" then
		state.timeLeft, state.counting = 0, true
		return true
	end
	return false
end

-- An admin ends the fight. The next step goes to the end, which pays everyone as usual. Returns whether one was running.
function Clock.finish(state: State): boolean
	if state.phase == "Fight" then
		state.timeLeft = 0
		return true
	end
	return false
end

<<<<<<< HEAD
-- Moves the clock on and returns the new phase if it changed.
function Clock.step(state: State, seconds: number, counts: Counts): Phase?
=======
-- 10 seconds when every squad is ready, 5 minutes when none are.
function Clock.breakLength(ready: number, all: number): number
	if all <= 0 then
		return LONGEST_BREAK
	end
	return SHORTEST_BREAK + (LONGEST_BREAK - SHORTEST_BREAK) * (all - ready) / all
end

-- Whether there are enough squads for a match, counting the bots that would join.
function Clock.hasEnough(counts: Counts): boolean
	return counts.ready + (counts.bots or 0) >= counts.needed
end

-- Moves the clock on and returns the new phase if it changed.
function Clock.step(state: State, seconds: number, counts: Counts): Phase?
	local enough = Clock.hasEnough(counts)
>>>>>>> feat/yard-screens
	local left = state.timeLeft - seconds
	if state.phase == "Break" then
		if counts.queued <= 0 then
			state.timeLeft, state.counting = 0, false
			return nil
		end
		-- More people queueing never makes it longer.
		local most = if counts.queued >= counts.all then ALL_QUEUED else LONGEST_WAIT
		state.timeLeft = if state.counting then math.clamp(left, 0, most) else most
		state.counting = true
		local enough = counts.queued + (counts.bots or 0) >= counts.needed
		if state.timeLeft == 0 and enough and not counts.searching then
			return enter(state, "Launch")
		end
	elseif state.phase == "Launch" then
		-- The platforms decide when the launch is over, not the timer.
		state.timeLeft = math.max(left, 0)
		if counts.launched then
			-- Those who boarded count, because rivals who leave during the ride still lost to whoever is left.
			state.contested = (counts.boarded or counts.alive) > 1
			return enter(state, "Fight")
		end
	elseif state.phase == "Fight" then
		state.timeLeft = left
		-- A test match with one squad has no rival to outlive, so it runs until that squad is gone.
		local over = counts.alive <= (if state.contested then 1 else 0)
		if over or left <= 0 then
			return enter(state, "End")
		end
	else
		state.timeLeft = left
		if left <= 0 or counts.again then
			return enter(state, "Break")
		end
	end
	return nil
end

-- How many seconds until the launch if one more squad got ready now. `counts` has that squad and its bots already.
-- Nothing if the match couldn't start even then, or if the clock isn't collecting squads.
function Clock.waitIfReady(state: State, counts: Counts): number?
	local phase = state.phase
	if not Clock.hasEnough(counts) or (phase ~= "Break" and phase ~= "Waiting" and phase ~= "Countdown") then
		return nil
	end
	-- Asks the clock's own rules, on a copy.
	local after = table.clone(state)
	if Clock.step(after, 0, counts) == "Launch" then
		return 0
	end
	if after.phase == "Waiting" then
		Clock.step(after, 0, counts)
	end
	return after.timeLeft
end

return Clock
