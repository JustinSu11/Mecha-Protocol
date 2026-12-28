--!strict
-- The safe ground that shrinks in the last two minutes of a fight, as in docs/DESIGN.md, without any Roblox objects.
-- The server drains whoever is outside, and a client draws the same circle from the published plan.
local UiText = require("./UiText")

local ArenaClose = {}

-- A place over the ground. How high it is doesn't matter.
export type Spot = { x: number, z: number }
export type Circle = { middle: Spot, radius: number }
-- The circle has the radius `start` until it moves, and `final` once it stands again.
export type Plan = { middle: Spot, start: number, final: number }

-- All times are seconds left in the fight: when the circle shows, when it starts moving and when it stands again.
ArenaClose.BEGINS_AT = 120
ArenaClose.MOVES_AT = 105
ArenaClose.STOPS_AT = 15
-- The share of its whole health that a mech loses each second outside.
ArenaClose.DRAIN = 0.02
-- The circle starts at least this far past the farthest mech.
local MARGIN = 200
local FINAL = 700
-- The edge is never faster than this share of the slowest fighter's walking speed, so everyone can outrun it. It may
-- always move this fast, in studs per second, so that one crawling mech doesn't keep the circle open.
local PACE, LEAST_PACE = 0.8, 20

local function distance(a: Spot, b: Spot): number
	return math.sqrt((a.x - b.x) ^ 2 + (a.z - b.z) ^ 2)
end

local function holds(circle: Circle, at: Spot): boolean
	return distance(circle.middle, at) <= circle.radius + 1e-6
end

local function between(a: Spot, b: Spot): Circle
	return { middle = { x = (a.x + b.x) / 2, z = (a.z + b.z) / 2 }, radius = distance(a, b) / 2 }
end

-- The circle through three places. Of three in a line, the one around the two farthest apart.
local function around(a: Spot, b: Spot, c: Spot): Circle
	local bx, bz, cx, cz = b.x - a.x, b.z - a.z, c.x - a.x, c.z - a.z
	local double = 2 * (bx * cz - bz * cx)
	if math.abs(double) < 1e-6 then
		local widest = between(a, b)
		for _, other in { between(a, c), between(b, c) } do
			if other.radius > widest.radius then
				widest = other
			end
		end
		return widest
	end
	local bb, cc = bx * bx + bz * bz, cx * cx + cz * cz
	local middle = { x = a.x + (cz * bb - bz * cc) / double, z = a.z + (bx * cc - cx * bb) / double }
	return { middle = middle, radius = distance(middle, a) }
end

-- The smallest circle that holds every place. Welzl's way, which is plenty fast for the mechs of one match.
local function smallest(positions: { Spot }): Circle
	local circle: Circle = { middle = positions[1], radius = 0 }
	for i, a in positions do
		if holds(circle, a) then
			continue
		end
		circle = { middle = a, radius = 0 }
		for j = 1, i - 1 do
			local b = positions[j]
			if holds(circle, b) then
				continue
			end
			circle = between(a, b)
			for k = 1, j - 1 do
				if not holds(circle, positions[k]) then
					circle = around(a, b, positions[k])
				end
			end
		end
	end
	return circle
end

-- Call once, `BEGINS_AT` seconds before the end. `positions` are all mechs still fighting, at least one, `slowest` is the
-- lowest walking speed among them, and `bounds` is the arena. The final circle stays inside the arena.
function ArenaClose.plan(positions: { Spot }, slowest: number, bounds: Circle): Plan
	local wanted = smallest(positions).middle
	local travel = math.max(slowest * PACE, LEAST_PACE) * (ArenaClose.MOVES_AT - ArenaClose.STOPS_AT)
	local function planFor(final: number): Plan
		-- Toward the arena's middle until a circle of this size fits.
		local out, room = distance(wanted, bounds.middle), math.max(bounds.radius - final, 0)
		local share = if out > room then room / out else 1
		local middle = {
			x = bounds.middle.x + (wanted.x - bounds.middle.x) * share,
			z = bounds.middle.z + (wanted.z - bounds.middle.z) * share,
		}
		local farthest = 0
		for _, at in positions do
			farthest = math.max(farthest, distance(middle, at))
		end
		local start = math.max(farthest + MARGIN, FINAL)
		return { middle = middle, start = start, final = math.max(FINAL, start - travel) }
	end
	-- A larger final circle moves the middle, which changes how large it has to be. This settles within a few rounds.
	local plan = planFor(FINAL)
	for _ = 1, 30 do
		local next = planFor(plan.final)
		if next.final <= plan.final + 0.5 then
			break
		end
		plan = next
	end
	return plan
end

function ArenaClose.radius(plan: Plan, secondsLeft: number): number
	local moved = (ArenaClose.MOVES_AT - secondsLeft) / (ArenaClose.MOVES_AT - ArenaClose.STOPS_AT)
	return plan.start + (plan.final - plan.start) * math.clamp(moved, 0, 1)
end

-- How far a place is from the circle's middle.
function ArenaClose.out(plan: Plan, at: Spot): number
	return distance(plan.middle, at)
end

-- The radius at the server's time `now`, on a screen that knows when the circle starts to move, as ArenaStorm
-- publishes it.
function ArenaClose.radiusAt(plan: Plan, movesAt: number, now: number): number
	return ArenaClose.radius(plan, ArenaClose.MOVES_AT - (now - movesAt))
end

-- Which way the nearest safe ground lies, seen along the camera's look over the ground: degrees to turn right from
-- straight ahead. The nearest safe ground of a place outside is always toward the middle.
function ArenaClose.bearing(at: Spot, middle: Spot, lookX: number, lookZ: number): number
	local x, z = middle.x - at.x, middle.z - at.z
	return math.deg(math.atan2(z * lookX - x * lookZ, x * lookX + z * lookZ))
end

-- Distances are said in tens of studs, so the number doesn't flicker while a mech walks.
local function studs(far: number): number
	return math.max(math.floor(far / 10 + 0.5) * 10, 10)
end

-- What the warning says while the circle stands still before it starts to move. Nothing once it moves.
function ArenaClose.warning(movesAt: number, now: number): string?
	local left = math.ceil(movesAt - now)
	return if left > 0 then `The arena closes in {UiText.clock(left)}` else nil
end

function ArenaClose.insideWords(toEdge: number): string
	return `You are inside, {studs(toEdge)} studs from the edge`
end

function ArenaClose.outsideWords(pastEdge: number): string
	return `Outside: get back in, {studs(pastEdge)} studs`
end

ArenaClose.OUTSIDE_COSTS = `You lose {ArenaClose.DRAIN * 100}% health a second and can't repair`

export type Box = { left: number, right: number, top: number, bottom: number }

-- The free room between what stands at the left and at the right in a line `height` tall, `top` down the screen, as its
-- left and right edge. The third result is where the first of them ends, or nothing without any.
local function line(screen: number, height: number, top: number, boxes: { Box }, gap: number): (number, number, number?)
	local from, to = gap, screen - gap
	local below: number? = nil
	for _, box in boxes do
		if box.bottom <= top or box.top >= top + height then
			continue
		end
		if (box.left + box.right) / 2 < screen / 2 then
			from = math.max(from, box.right + gap)
		else
			to = math.min(to, box.left - gap)
		end
		below = math.min(below or math.huge, box.bottom + gap)
	end
	return from, to, below
end

-- How wide a plate `height` tall can be at the top, beside what stands there.
function ArenaClose.room(screen: number, height: number, top: number, boxes: { Box }, gap: number): number
	local from, to = line(screen, height, top, boxes, gap)
	return to - from
end

-- What the warning keeps clear of for a plate in the middle, KNOCKED OVER: the room at its left stays the warning's.
function ArenaClose.leftOf(plate: Box, screen: number): Box
	return { left = plate.left, right = math.max(plate.right, screen), top = plate.top, bottom = plate.bottom }
end

-- Where the warning's plate goes: its left and top edge. It stands in the middle, `top` down the screen, unless
-- something of the fight's own screen is there. Then it moves aside to the free room between, or else down to
-- the first line with enough room.
function ArenaClose.place(
	screen: number,
	width: number,
	height: number,
	top: number,
	boxes: { Box },
	gap: number
): (number, number)
	-- Each round that is hit passes at least one box, so this many rounds are enough.
	for _ = 1, #boxes + 1 do
		local from, to, below = line(screen, height, top, boxes, gap)
		local middle = (screen - width) / 2
		if to - from >= width then
			return math.clamp(middle, from, to - width), top
		elseif not below then
			return middle, top
		end
		top = below
	end
	return (screen - width) / 2, top
end

return ArenaClose
