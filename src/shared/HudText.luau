--!strict
-- Turns the match state the server publishes into the words on the HUD.
local HudText = {}

export type State = {
	phase: string,
	timeLeft: number,
	ready: number,
	needed: number,
	alive: number,
	isReady: boolean,
}

local function clock(seconds: number): string
	return string.format("%d:%02d", seconds // 60, seconds % 60)
end

function HudText.format(state: State): string
	local time = clock(state.timeLeft)
	local squads = `{state.ready} ready, {state.needed} needed\n`
		.. (if state.isReady then "Your squad is ready" else "Your squad is not ready")
	if state.phase == "Break" then
		return `Next match in {time}\n{squads}`
	elseif state.phase == "Waiting" then
		return `Waiting for more squads\n{squads}`
	elseif state.phase == "Countdown" then
		return `Launching in {time}\n{squads}`
	elseif state.phase == "Launch" then
		return `Reaching the arena in {time}`
	elseif state.phase == "Fight" then
		return `Time left {time}\n{state.alive} {if state.alive == 1 then "squad" else "squads"} alive`
	elseif state.phase == "End" then
		return "Match over"
	end
	return ""
end

return HudText
