--!strict
-- The steps of a new player's first fight, what the HUD says in each, and where its marker goes on the screen.
local FirstFight = {}

-- Walk to the practice arena, aim at the target and hit it, break it, repair, open the Rustbox, go to an airlock.
export type Stage = "Walk" | "Aim" | "Break" | "Repair" | "Crate" | "Airlock"
export type Facts = {
	inArena: boolean,
	wasHit: boolean,
	isDestroyed: boolean,
	-- Whether the player's own mech has nothing to repair.
	isWhole: boolean,
	hasOpened: boolean,
	isReady: boolean,
}
export type Input = "Keys" | "Touch" | "Gamepad"
export type View = {
	input: Input,
	isPiloting: boolean,
	-- Whether the crosshair was on the target already.
	hasAimed: boolean,
	isRepairing: boolean,
}

-- How far the marker stays from the edges of the screen, in pixels.
local MARGIN = 40

-- The step after looking at the facts. Nothing once it is all done.
function FirstFight.next(stage: Stage, facts: Facts): Stage?
	if stage == "Repair" then
		return if facts.isWhole then "Crate" else "Repair"
	elseif stage == "Crate" then
		return if facts.hasOpened then "Airlock" else "Crate"
	elseif stage == "Airlock" then
		return if facts.isReady then nil else "Airlock"
	elseif facts.isDestroyed then
		return "Repair"
	elseif not facts.inArena then
		return "Walk"
	end
	return if facts.wasHit then "Break" else "Aim"
end

-- Whether the step is part of the fight itself, which the player does in their mech.
function FirstFight.isFight(stage: Stage): boolean
	return stage == "Walk" or stage == "Aim" or stage == "Break"
end

local function pick(input: Input, keys: string, touch: string, gamepad: string): string
	return if input == "Keys" then keys elseif input == "Touch" then touch else gamepad
end

function FirstFight.prompt(stage: Stage, view: View): string
	local input = view.input
	if stage == "Crate" then
		return if view.isPiloting
			then `{pick(input, "Press X", "Tap Leave mech", "Press Y")} to go open your free Rustbox`
			else "Open your free Rustbox: Shop, then Crates"
	elseif not view.isPiloting then
		return "Get in your mech at the rig"
	elseif stage == "Walk" then
		return `Walk to the marker with {pick(input, "W A S D", "your left thumb", "the left stick")}`
	elseif stage == "Aim" then
		return if view.hasAimed
			then pick(input, "Hold the left mouse button to fire", "Hold Fire", "Hold RT to fire")
			else "Put your crosshair on the red mech"
	elseif stage == "Break" then
		return "Shoot its parts off until it explodes"
	elseif stage == "Repair" then
		return if view.isRepairing
			then "Repairing, stay still"
			else `Stand still and {pick(input, "press R", "tap Repair", "press X")} to repair`
	end
	return "Walk into an airlock for a real match"
end

-- Where the marker goes for a spot that the camera sees at `x` and `y`, in pixels. A negative `depth` is behind it.
-- A spot outside the screen puts the marker at the edge on the side to turn to.
function FirstFight.markerAt(x: number, y: number, depth: number, width: number, height: number): (number, number)
	if depth < 0 then
		-- What is behind the camera comes out mirrored.
		return if x > width / 2 then MARGIN else width - MARGIN, height / 2
	end
	return math.clamp(x, MARGIN, width - MARGIN), math.clamp(y, MARGIN, height - MARGIN)
end

return FirstFight
