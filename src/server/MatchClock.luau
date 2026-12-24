--!strict
-- The match cycle from docs/DESIGN.md as pure rules: break, launch, fight and end.
-- The server feeds in time and squad counts, so Lune can test it without Roblox.
local Clock = {}

export type Phase = "Break" | "Waiting" | "Countdown" | "Launch" | "Fight" | "End"
-- What an admin can do to the clock from the panel.
export type Step = "start" | "skip" | "end"
-- `enoughFor` is how many seconds of the break there have been enough squads for a match, without a gap.
export type State = { phase: Phase, timeLeft: number, waited: number, enoughFor: number?, contested: boolean }
-- `all` and `ready` count the squads of players. `bots` are the squads of bots that would join the ready ones.
-- `boarded` counts the squads that went up, bots too, and `alive` those that still have a working mech.
-- While `searching`, the arena still looks for places for its lifts, so a launch has to wait.
export type Counts = {
	all: number,
	ready: number,
	bots: number?,
	needed: number,
	alive: number,
	boarded: number?,
	launched: boolean,
	searching: boolean?,
}

-- Seconds.
local SHORTEST_BREAK = 10
local LONGEST_BREAK = 300
-- The longest wait once enough squads are ready, counting the bots that would join.
local LONGEST_WAIT = 60
local LENGTHS: { [Phase]: number } = {
	Break = LONGEST_BREAK,
	Waiting = 0,
	Countdown = 10,
	Launch = 15,
	Fight = 360,
	End = 5,
}

local function enter(state: State, phase: Phase): Phase
	state.phase = phase
	state.timeLeft = LENGTHS[phase]
	state.waited = 0
	state.enoughFor = nil
	return phase
end

function Clock.new(): State
	return { phase = "Break", timeLeft = LONGEST_BREAK, waited = 0, contested = false }
end

-- Starts a new break from any phase, such as after a launch that failed.
function Clock.restart(state: State)
	enter(state, "Break")
end

-- An admin ends the break or the countdown now. The next step launches, or waits if too few squads are ready.
-- Returns whether there was anything to skip.
function Clock.skip(state: State): boolean
	if state.phase == "Break" then
		state.waited = LONGEST_BREAK
		state.timeLeft = 0
		return true
	elseif state.phase == "Countdown" then
		state.timeLeft = 0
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
	local left = state.timeLeft - seconds
	if state.phase == "Break" then
		state.waited += seconds
		local target = Clock.breakLength(counts.ready, counts.all) - state.waited
		if enough then
			local enoughFor = if state.enoughFor then state.enoughFor + seconds else 0
			state.enoughFor = enoughFor
			target = math.min(target, LONGEST_WAIT - enoughFor)
		else
			state.enoughFor = nil
		end
		if target < left then
			-- Squads getting ready shorten the break, but never to a surprise launch.
			target = math.max(target, math.min(left, SHORTEST_BREAK))
		end
		state.timeLeft = math.max(target, 0)
		if state.timeLeft == 0 and not (enough and counts.searching) then
			return enter(state, if enough then "Launch" else "Waiting")
		end
	elseif state.phase == "Waiting" then
		if enough then
			return enter(state, "Countdown")
		end
	elseif state.phase == "Countdown" then
		state.timeLeft = math.max(left, 0)
		if not enough then
			return enter(state, "Waiting")
		elseif left <= 0 and not counts.searching then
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
		if left <= 0 then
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
