--!strict
-- When a gun that has to charge may fire. Times are in seconds, from any one clock.
local Charge = {}

-- `since` is when it started, and `heldAt` when the trigger was last held with the target in reach. `press` goes up
-- each time the player presses the trigger again.
export type State = { since: number, heldAt: number, press: number }

-- Players send the trigger 10 times a second. A longer gap than this means they let go.
local RELEASED_AFTER = 0.35

function Charge.isHeld(state: State, now: number): boolean
	return now - state.heldAt <= RELEASED_AFTER
end

-- Call while the trigger is held. Returns the new state, and whether the gun fires now.
function Charge.hold(state: State?, now: number, length: number, press: number): (State, boolean)
	local goesOn = state ~= nil and state.press == press and Charge.isHeld(state, now)
	local since = if state and goesOn then state.since else now
	return { since = since, heldAt = now, press = press }, now - since >= length
end

return Charge
