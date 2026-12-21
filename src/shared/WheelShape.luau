--!strict
-- Pure geometry of a wheel of options: a ring cut into equal wedges, the first one at the top and the rest clockwise.
-- Positions are in pixels from the middle, with y pointing down as on a screen. Angles are in radians, 0 at the right
-- and clockwise.
local WheelShape = {}

local TOP = -math.pi / 2
-- Roblox draws a line at most 100 pixels thick. This leaves room for the overlap.
local LEAST_RINGS, THICKEST = 4, 85

-- How big the ring is on a screen this tall, as its outer and inner radius. Around a pilot it leaves more room in the
-- middle, so they stay visible.
function WheelShape.radii(height: number, isPhone: boolean, isAroundPilot: boolean): (number, number)
	if isAroundPilot then
		local outer = height * if isPhone then 0.355 else 0.315
		return outer, outer * 0.53
	end
	local outer = height * if isPhone then 0.43 else 0.37
	return outer, outer * 0.36
end

-- The option in the direction of a point, however far out it is. Nothing in the hole in the middle.
function WheelShape.at(x: number, y: number, count: number, inner: number): number?
	if count < 1 or math.sqrt(x * x + y * y) < inner then
		return nil
	end
	local step = 2 * math.pi / count
	return math.floor((math.atan2(y, x) - TOP) / step + 0.5) % count + 1
end

-- Where a wedge starts and ends at this radius, with a gap in pixels between two neighbors.
function WheelShape.span(index: number, count: number, radius: number, gap: number): (number, number)
	local step = 2 * math.pi / count
	local middle = TOP + (index - 1) * step
	local trim = gap / 2 / radius
	return middle - step / 2 + trim, middle + step / 2 - trim
end

export type Ring = { radius: number, thickness: number }

-- The arcs that fill the wheel from its hole to its edge, from the inside out. Two neighbors overlap by this many
-- pixels, so no line shows between them. None is thicker than Roblox can draw.
function WheelShape.rings(inner: number, outer: number, overlap: number): { Ring }
	local deep = outer - inner
	local count = math.max(LEAST_RINGS, math.ceil(deep / THICKEST))
	local thickness = (deep + (count - 1) * overlap) / count
	local rings: { Ring } = {}
	for index = 1, count do
		rings[index] = { radius = inner + thickness / 2 + (index - 1) * (thickness - overlap), thickness = thickness }
	end
	return rings
end

export type Line = { fromX: number, fromY: number, toX: number, toY: number }

-- The two straight strips along the sides of a wedge, as the line in the middle of each. They give the wedge clean
-- sides, because Roblox cuts the end of a thick arc at a slant.
function WheelShape.sides(
	index: number,
	count: number,
	inner: number,
	outer: number,
	gap: number,
	thickness: number
): { Line }
	local step = 2 * math.pi / count
	local middle = TOP + (index - 1) * step
	local off = (gap + thickness) / 2
	local near, far = math.sqrt(math.max(inner * inner - off * off, 0)), math.sqrt(outer * outer - off * off)
	local lines: { Line } = {}
	for place, inward in { 1, -1 } do
		local angle = middle - inward * step / 2
		local x, y = math.cos(angle), math.sin(angle)
		-- Square to the side, into the wedge.
		local acrossX, acrossY = -y * inward * off, x * inward * off
		lines[place] = {
			fromX = x * near + acrossX,
			fromY = y * near + acrossY,
			toX = x * far + acrossX,
			toY = y * far + acrossY,
		}
	end
	return lines
end

-- The point in the middle of a wedge.
function WheelShape.middle(index: number, count: number, radius: number): (number, number)
	local angle = TOP + (index - 1) * 2 * math.pi / count
	return radius * math.cos(angle), radius * math.sin(angle)
end

return WheelShape
