--!strict
-- The steps of a new player's first fight, what the HUD says in each, and where its marker goes on the screen.
local FirstFight = {}

-- Walk to the practice arena, aim at the target and hit it, break it, open the Rustbox, and get into a match: go to an airlock,
-- or press FIGHT in a hangar with a yard.
export type Stage = "Walk" | "Aim" | "Break" | "Crate" | "Airlock"
export type Facts = {
	inArena: boolean,
	wasHit: boolean,
	isDestroyed: boolean,
	hasOpened: boolean,
	isReady: boolean,
}
export type Input = "Keys" | "Touch" | "Gamepad"
export type View = {
	input: Input,
	isPiloting: boolean,
	-- Whether the crosshair was on the target already.
	hasAimed: boolean,
	-- Whether the free Rustbox didn't open by itself, so the player has to do it in the shop.
	hasCrateFailed: boolean,
	-- Whether a match runs, so that no airlock takes anyone until it is over.
	isMatchOn: boolean?,
	-- Whether the hangar has a yard in place of airlocks.
	hasYard: boolean?,
	-- The names of the buttons on the player's controller.
	pad: { open: string, fire: string },
}

-- How far the middle of the marker stays from the edges of the screen and from what else is on it, in pixels.
-- The marker is a turned square, so its corners reach almost 20.
local MARGIN, GAP = 40, 21

-- The arrows on the ground lie to the left of the player's mech, because straight ahead it would hide them, and bend in
-- to the red one. In studs: how far to the left they start and end, and how far ahead they start.
local NEAR_ASIDE, FAR_ASIDE, FIRST_AHEAD = 72, 20, 30
-- They start out this many degrees to the left and arrive this many to the right. The shares of the whole way over which
-- they keep to that.
local LEAN, TURN, SWING, BEND = math.rad(8), math.rad(30), 0.38, 0.31
-- How long and how wide the first and the last arrow are, one for how many studs of the way, and how much farther apart
-- they get. From behind the player's mech that makes them look about the same size.
local FIRST_LONG, LAST_LONG, FIRST_WIDE, LAST_WIDE, STEP, GROWS = 37, 82, 40, 60, 62, 0.8
-- The shares of the way over which an arrow fades in and out.
local FADES_IN, FADES_OUT = 0.05, 0.08
-- Closer to the red mech than this nobody needs a way to it, in studs.
local LEAST_WAY = 180

-- A part of the screen that the marker stays out of, such as the prompt, a button or the crosshair.
export type Box = { left: number, right: number, top: number, bottom: number }

-- Whether two mechs can hurt each other, as far as first fights go. The target of one only trades damage with the new
-- player it stands there for. A player's mech is named after their user ID.
function FirstFight.mayTrade(one: Instance, other: Instance): boolean
	local first, second = one:GetAttribute("TargetOf"), other:GetAttribute("TargetOf")
	return (first == nil or other.Name == tostring(first)) and (second == nil or one.Name == tostring(second))
end

-- The step after looking at the facts. Nothing once it is all done.
function FirstFight.next(stage: Stage, facts: Facts): Stage?
	if stage == "Crate" then
		return if facts.hasOpened then "Airlock" else "Crate"
	elseif stage == "Airlock" then
		return if facts.isReady then nil else "Airlock"
	elseif facts.isDestroyed then
		return "Crate"
	elseif not facts.inArena then
		return "Walk"
	end
	return if facts.wasHit then "Break" else "Aim"
end

-- Whether the step is part of the fight itself, which the player does in their mech.
function FirstFight.isFight(stage: Stage): boolean
	return stage == "Walk" or stage == "Aim" or stage == "Break"
end

-- Whether a match runs, by the phase the server publishes. The squads that left have their airlocks shut behind them,
-- and walking into one of the others counts for nothing yet.
function FirstFight.isMatchOn(phase: unknown): boolean
	return phase == "Launch" or phase == "Fight" or phase == "End"
end

-- One arrow on the ground: where its back and its tip are, in studs to the left of the player's mech and ahead of it,
-- toward the red one. `shown` goes from 0 to 1.
export type Spot = { left: number, ahead: number }
export type Arrow = { back: Spot, tip: Spot, wide: number, shown: number }

-- The arrows that lead to a red mech `distance` studs from where they start. None once the player is there, who has `left`
-- studs to go. `glide` goes from 0 to 1 while each arrow moves to where the next one was.
function FirstFight.arrows(distance: number, left: number, glide: number): { Arrow }
	local arrows: { Arrow } = {}
	if left < LEAST_WAY or distance < LEAST_WAY then
		return arrows
	end
	local way = distance - FIRST_AHEAD
	-- A curve through four points: the start, where it heads from there, where it arrives from, and the end.
	local aside = {
		NEAR_ASIDE,
		NEAR_ASIDE + math.sin(LEAN) * way * SWING,
		FAR_ASIDE + math.sin(TURN) * way * BEND,
		FAR_ASIDE,
	}
	local ahead = {
		FIRST_AHEAD,
		FIRST_AHEAD + math.cos(LEAN) * way * SWING,
		distance - math.cos(TURN) * way * BEND,
		distance,
	}
	local function at(points: { number }, t: number): number
		local u = 1 - t
		return u ^ 3 * points[1] + 3 * u * u * t * points[2] + 3 * u * t * t * points[3] + t ^ 3 * points[4]
	end
	local function heading(points: { number }, t: number): number
		local u = 1 - t
		return u * u * (points[2] - points[1]) + 2 * u * t * (points[3] - points[2]) + t * t * (points[4] - points[3])
	end
	local count = math.round(way / STEP)
	for index = 0, count - 1 do
		local share = (index + glide) / count
		local t = share * (1 + GROWS * share) / (1 + GROWS)
		local x, y = heading(aside, t), heading(ahead, t)
		local half = (FIRST_LONG + (LAST_LONG - FIRST_LONG) * share) / 2 / math.sqrt(x * x + y * y)
		table.insert(arrows, {
			back = { left = at(aside, t) - x * half, ahead = at(ahead, t) - y * half },
			tip = { left = at(aside, t) + x * half, ahead = at(ahead, t) + y * half },
			wide = FIRST_WIDE + (LAST_WIDE - FIRST_WIDE) * share,
			shown = math.clamp(math.min(share / FADES_IN, (1 - share) / FADES_OUT), 0, 1),
		})
	end
	return arrows
end

local function pick(input: Input, keys: string, touch: string, gamepad: string): string
	return if input == "Keys" then keys elseif input == "Touch" then touch else gamepad
end

-- Phones have little room, so what they show is shorter.
function FirstFight.prompt(stage: Stage, view: View): string
	local input = view.input
	local isTouch = input == "Touch"
	if stage == "Crate" then
		if view.isPiloting then
			return if isTouch
				then "Tap Leave: open your Rustbox"
				else `Press {pick(input, "X", "", view.pad.open)} to open your free Rustbox`
		elseif not view.hasCrateFailed then
			return "Here comes your free Rustbox"
		end
		return if isTouch then "Free Rustbox: Shop, then Crates" else "Open your free Rustbox: Shop, then Crates"
	elseif stage == "Airlock" and view.hasYard then
		return if isTouch then "Tap FIGHT" else "Press FIGHT for a real match"
	elseif not view.isPiloting then
		return "Get in your mech at the rig"
	elseif stage == "Walk" then
		return if isTouch
			then "Left thumb to move"
			else `Walk to the marker with {pick(input, "W A S D", "", "the left stick")}`
	elseif stage == "Aim" then
		return if view.hasAimed
			then pick(
				input,
				"Hold the left mouse button to fire",
				"Hold the Fire button",
				`Hold {view.pad.fire} to fire`
			)
			elseif isTouch then "Aim at the red mech"
			else "Put your crosshair on the red mech"
	elseif stage == "Break" then
		return if isTouch then "Shoot it until it explodes" else "Shoot its parts off until it explodes"
	elseif view.isMatchOn then
		return if isTouch then "Next match after this one" else "The next match opens after this one"
	end
	return if isTouch then "Walk into an airlock" else "Walk into an airlock for a real match"
end

local function isClear(x: number, y: number, boxes: { Box }): boolean
	for _, box in boxes do
		if x > box.left - GAP and x < box.right + GAP and y > box.top - GAP and y < box.bottom + GAP then
			return false
		end
	end
	return true
end

-- The closest place to `x` and `y` that touches none of the boxes. Without one, the marker stays where it is.
local function moveClear(x: number, y: number, width: number, height: number, boxes: { Box }): (number, number)
	if isClear(x, y, boxes) then
		return x, y
	end
	-- The closest clear place is always next to the side of a box, or where the sides of two boxes meet.
	local columns, rows = { x }, { y }
	for _, box in boxes do
		table.insert(columns, box.left - GAP)
		table.insert(columns, box.right + GAP)
		table.insert(rows, box.top - GAP)
		table.insert(rows, box.bottom + GAP)
	end
	local bestX, bestY, least = x, y, math.huge
	for _, column in columns do
		for _, row in rows do
			local distance = (column - x) ^ 2 + (row - y) ^ 2
			local isInside = column >= MARGIN and column <= width - MARGIN and row >= MARGIN and row <= height - MARGIN
			if isInside and distance < least and isClear(column, row, boxes) then
				bestX, bestY, least = column, row, distance
			end
		end
	end
	return bestX, bestY
end

-- Where the marker goes for a spot that the camera sees at `x` and `y`, in pixels. A negative `depth` is behind it.
-- A spot outside the screen puts the marker at the edge on the side to turn to. It moves out of the way of `boxes`.
function FirstFight.markerAt(
	x: number,
	y: number,
	depth: number,
	width: number,
	height: number,
	boxes: { Box }
): (number, number)
	if depth < 0 then
		-- What is behind the camera comes out mirrored.
		local edge = if x > width / 2 then MARGIN else width - MARGIN
		return moveClear(edge, height / 2, width, height, boxes)
	end
	local left, top = math.clamp(x, MARGIN, width - MARGIN), math.clamp(y, MARGIN, height - MARGIN)
	return moveClear(left, top, width, height, boxes)
end

return FirstFight
