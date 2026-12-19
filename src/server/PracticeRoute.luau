--!strict
-- The way from the hangar ring into a practice arena, corner by corner. The straight line goes through walls.
local PracticeRoute = {}

-- All in studs. The middle of the ring's walkway is this much closer to the middle of the map than an arena's middle.
local TO_RING = 1343
-- The corners from the walkway into the arena, along the arena's own X and Z. Its front faces the middle of the map.
-- Danny's agent measured these in Solo.
local CORNERS = { { 238, -1140 }, { 238, -705 }, { -162, -705 }, { -162, -285 } }
-- The walkway is round, so the way along it has a corner every so many degrees.
local BEND = math.rad(3)
-- Docks are next to the first hallway, which ends this far in front of an arena's middle.
local DOCKS_END = -765
-- A corner this close counts as reached. Someone farther off the way than `STRAYED` is led back to it first.
local REACHED, STRAYED = 50, 60

local function flat(point: Vector3): Vector3
	return Vector3.new(point.X, 0, point.Z)
end

-- The point closest to `at` on the line between two others.
local function closest(at: Vector3, from: Vector3, to: Vector3): Vector3
	local line = to - from
	local length = line.Magnitude
	if length < 0.01 then
		return from
	end
	return from + line * math.clamp((at - from):Dot(line) / length ^ 2, 0, 1)
end

-- Every corner from where a mech is, on the ground. `arena` is the middle of the practice arena.
local function cornersFrom(at: Vector3, arena: CFrame, middle: Vector3): { Vector3 }
	local radius = (flat(arena.Position) - middle).Magnitude - TO_RING
	local into: { Vector3 } = {}
	for _, corner in CORNERS do
		table.insert(into, flat(arena:PointToWorldSpace(Vector3.new(corner[1], 0, corner[2]))))
	end
	local start, goal = at - middle, into[1] - middle
	local bearing = math.atan2(start.Z, start.X)
	local turn = math.atan2(goal.Z, goal.X) - bearing
	-- The shorter way around.
	turn = (turn + math.pi) % (2 * math.pi) - math.pi
	local corners: { Vector3 } = {}
	local bends = math.ceil(math.abs(turn) / BEND)
	for bend = 0, bends do
		local angle = bearing + turn * (if bends == 0 then 0 else bend / bends)
		table.insert(corners, middle + Vector3.new(math.cos(angle), 0, math.sin(angle)) * radius)
	end
	table.move(into, 1, #into, #corners + 1, corners)
	return corners
end

-- Where a mech at `position` goes next, at its own height. Nothing once it is inside the arena. `center` is the middle
-- of the map.
function PracticeRoute.next(position: Vector3, arena: CFrame, center: Vector3): Vector3?
	local at = flat(position)
	local corners = cornersFrom(at, arena, flat(center))
	local best, least, ahead = corners[1], math.huge, 2
	for index = 2, #corners do
		local point = closest(at, corners[index - 1], corners[index])
		local distance = (point - at).Magnitude
		if distance < least then
			best, least, ahead = point, distance, index
		end
	end
	local height = Vector3.yAxis * position.Y
	if least > STRAYED then
		-- From a dock, the hallway can be closer than the walkway, but there is a wall in between.
		local isByDocks = arena:PointToObjectSpace(position).Z < DOCKS_END
		return (if isByDocks then corners[1] else best) + height
	end
	for index = ahead, #corners do
		if (corners[index] - at).Magnitude > REACHED then
			return corners[index] + height
		end
	end
	return nil
end

return PracticeRoute
