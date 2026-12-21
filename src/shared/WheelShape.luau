--!strict
-- Pure geometry of a wheel of options: a ring cut into equal wedges, the first one at the top and the rest clockwise.
-- Positions are in pixels from the middle, with y pointing down as on a screen. Angles are in radians, 0 at the right
-- and clockwise.
local WheelShape = {}

local TOP = -math.pi / 2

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

-- The point in the middle of a wedge.
function WheelShape.middle(index: number, count: number, radius: number): (number, number)
	local angle = TOP + (index - 1) * 2 * math.pi / count
	return radius * math.cos(angle), radius * math.sin(angle)
end

return WheelShape
