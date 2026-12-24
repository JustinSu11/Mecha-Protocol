--!strict
-- Whether a loose piece of the arena stands right in front of the camera and hides the fight. The camera's own check for
-- walls can't find such a piece: most of them don't collide, and others stand just beside the line to the mech.
local ViewBlock = {}

-- A piece farther from the camera than this is part of the scenery, in studs.
ViewBlock.NEAR = 60
-- The share of the screen a piece may cover. One that already gave way comes back at the lower share, so it never
-- flickers.
local HIDES, RETURNS = 0.2, 0.1
-- How far the middle of the screen reaches to each side, as a share of the half. The mech and the crosshair are there.
local MIDDLE = 1 / 3
-- The screen is checked at this many points.
local COLUMNS, ROWS = 12, 8

-- Between which distances a line is inside a box, along one of its sides.
local function span(at: number, along: number, reach: number): (number, number)
	if math.abs(along) < 1e-6 then
		return if math.abs(at) > reach then math.huge else -math.huge, math.huge
	end
	local one, other = (-reach - at) / along, (reach - at) / along
	return math.min(one, other), math.max(one, other)
end

-- How far along `way` a box starts, or nothing if the line misses it. Both are seen from the box itself.
local function enter(from: Vector3, way: Vector3, half: Vector3): number?
	local x, pastX = span(from.X, way.X, half.X)
	local y, pastY = span(from.Y, way.Y, half.Y)
	local z, pastZ = span(from.Z, way.Z, half.Z)
	local first = math.max(x, y, z, 0)
	return if first <= math.min(pastX, pastY, pastZ) then first else nil
end

-- The share of the screen that a box covers closer than `within` studs, and whether it reaches the middle.
-- `fieldOfView` is from top to bottom in degrees, and `aspect` is the screen's width divided by its height.
function ViewBlock.share(
	camera: CFrame,
	fieldOfView: number,
	aspect: number,
	within: number,
	frame: CFrame,
	size: Vector3
): (number, boolean)
	local from, half = frame:PointToObjectSpace(camera.Position), size / 2
	local tall = math.tan(math.rad(fieldOfView) / 2)
	local covered, isMiddle = 0, false
	for column = 1, COLUMNS do
		local x = (2 * column - 1) / COLUMNS - 1
		for row = 1, ROWS do
			local y = (2 * row - 1) / ROWS - 1
			local way = camera:VectorToWorldSpace(Vector3.new(x * tall * aspect, y * tall, -1).Unit)
			local at = enter(from, frame:VectorToObjectSpace(way), half)
			if at and at < within then
				covered += 1
				isMiddle = isMiddle or math.abs(x) < MIDDLE
			end
		end
	end
	return covered / (COLUMNS * ROWS), isMiddle
end

-- Whether the piece has to give way. `wasHidden` says whether it already did.
function ViewBlock.hides(share: number, isMiddle: boolean, wasHidden: boolean): boolean
	return isMiddle and share >= (if wasHidden then RETURNS else HIDES)
end

return ViewBlock
