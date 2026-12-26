--!strict
-- The match cycle from docs/DESIGN.md as pure rules: break, launch, fight and end.
-- The server feeds in time and squad counts, so Lune can test it without Roblox.
local Clock = {}

export type Phase = "Break" | "Launch" | "Fight" | "End"
-- What an admin can do to the clock from the panel.
export type Step = "start" | "skip" | "end"
-- `counting` is whether the break has a clock, which it only has while somebody is queued. `decided` is how many seconds ago
-- the last rival was destroyed.
export type State = { phase: Phase, timeLeft: number, counting: boolean, contested: boolean, decided: number? }
-- `all` counts the squads on the server, and `queued` those of them that wait for the next match. `bots` are the squads of bots
-- that would join them. `boarded` counts the squads that went up, bots too, and `alive` those that still have a working mech.
-- `again` is whether everyone of the last match who is still here is queued again.
-- While `searching`, the arena still looks for places for its lifts, so a launch has to wait.
-- `wait` is how many seconds a match's own server waits at most, where everyone comes for this match.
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
	wait: number?,
}

-- Seconds. A match starts this long after the first squad queued at most, and sooner once every squad is queued.
local LONGEST_WAIT, ALL_QUEUED = 20, 5
-- A decided fight goes on for this long, so the winner sees the last mech explode, in their own.
local LAST_LOOK = 2.5
-- When it was the last player whose mech was destroyed, the results wait on their screen until they saw who did it. That is
-- SHOWN_FOR in WreckPlate, and it doesn't come off the time for the results. The match ends up to half a second after the
-- mech is gone, and with the whole 4 seconds the results counted down from 11 (seen in Studio on 2026-12-25).
local WRECK_LOOK = 3.5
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
	state.decided = nil
	return phase
end

function Clock.new(): State
	return { phase = "Break", timeLeft = 0, counting = false, contested = false }
end

-- Starts a new break from any phase, such as after a launch that failed.
function Clock.restart(state: State)
	enter(state, "Break")
end

-- An admin ends the break, with `left` seconds to go at most. Then it launches, if anyone is queued. Returns whether there was
-- a break to skip.
function Clock.skip(state: State, left: number?): boolean
	if state.phase == "Break" then
		local most = left or 0
		state.timeLeft = if state.counting then math.min(state.timeLeft, most) else most
		state.counting = true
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

-- Moves the clock on and returns the new phase if it changed.
function Clock.step(state: State, seconds: number, counts: Counts): Phase?
	local left = state.timeLeft - seconds
	if state.phase == "Break" then
		if counts.queued <= 0 then
			state.timeLeft, state.counting = 0, false
			return nil
		end
		-- More people queueing never makes it longer.
		local most = counts.wait or (if counts.queued >= counts.all then ALL_QUEUED else LONGEST_WAIT)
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
		state.decided = if over and counts.alive > 0 then (state.decided or 0) + seconds else nil
		if left <= 0 or (over and (state.decided or LAST_LOOK) >= LAST_LOOK) then
			enter(state, "End")
			state.timeLeft += if counts.alive == 0 then WRECK_LOOK else 0
			return "End"
		end
	else
		state.timeLeft = left
		if left <= 0 or counts.again then
			return enter(state, "Break")
		end
	end
	return nil
end

return Clock
