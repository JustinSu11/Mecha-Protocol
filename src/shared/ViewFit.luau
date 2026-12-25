--!strict
-- How far a camera has to stand from a thing that turns, so no corner of it ever leaves the picture.
local ViewFit = {}

-- A little air around it.
local AIR = 1.05

-- `size` is the thing's box. The camera looks down at its middle by `tilt` and sees `field` from top to bottom, both in
-- radians. `aspect` is the picture's width for its height.
function ViewFit.distance(
	size: { X: number, Y: number, Z: number },
	tilt: number,
	field: number,
	aspect: number
): number
	-- Turning, the box sweeps out a cylinder.
	local radius, half = math.sqrt(size.X * size.X + size.Z * size.Z) / 2, size.Y / 2
	local slope, sin, cos = math.tan(field / 2), math.sin(math.abs(tilt)), math.cos(tilt)
	local wide = radius * math.sqrt(1 / (slope * aspect) ^ 2 + cos * cos) + half * sin
	local tall = (half * cos + radius * sin) / slope + radius * cos + half * sin
	return math.max(wide, tall) * AIR
end

-- How far a camera stands from a part, by the ball around its box. `field` is from top to bottom, so a picture taller
-- than wide sees less from side to side, and the camera stands further back there.
function ViewFit.around(size: { X: number, Y: number, Z: number }, field: number, aspect: number?): number
	local slope = math.tan(field / 2) * math.min(aspect or 1, 1)
	return math.sqrt(size.X ^ 2 + size.Y ^ 2 + size.Z ^ 2) / 2 / slope * AIR
end

-- How much bigger than its frame the picture of a turning part can be, up to `most`, before the frame cuts off its top or
-- bottom. The camera stands `around` it.
function ViewFit.grow(size: { X: number, Y: number, Z: number }, tilt: number, field: number, most: number): number
	local radius, half = math.sqrt(size.X * size.X + size.Z * size.Z) / 2, size.Y / 2
	local sin, cos = math.sin(math.abs(tilt)), math.cos(tilt)
	local nearest = ViewFit.around(size, field) - radius * cos - half * sin
	return math.clamp(math.tan(field / 2) * nearest / (half * cos + radius * sin), 1, most)
end

return ViewFit
