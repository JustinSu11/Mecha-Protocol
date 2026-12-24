--!strict
-- The rules of spotting: a pilot points the crosshair at an enemy and presses the key, and the enemy carries a red tag
-- for the pilot's whole squad. Robocraft worked the same way, and its 15 and 5 seconds are used here.
local Spotting = {}

-- How long an enemy stays spotted, and how long a pilot waits after a press that found nobody, in seconds.
Spotting.LASTS, Spotting.MISS_WAIT = 15, 5
-- How far away an enemy can be, in studs: as far as the crosshair aims.
Spotting.FAR = 3000
-- How far beside an enemy the crosshair may point, in degrees.
Spotting.BESIDE = 2
-- How far from the middle of a mech the points go that have to be in sight, as a share of its size. The edge is at 0.5.
local SPREAD = 0.375

-- What a player's device gets to know about a mech with a tag. It can be too far away to be loaded there.
export type Tag = {
	-- The name of the mech's model.
	id: string,
	-- The name of its pilot.
	name: string,
	isFriend: boolean,
	-- How much of its Power is left, from 0 to 1.
	power: number,
	-- Where its root is, and how to get from there to the middle of its top.
	at: Vector3,
	over: Vector3,
}

-- The point of a mech's box that is closest to where someone at `from` looks, and how many degrees beside it they look.
-- `look` is one stud long.
function Spotting.closest(from: Vector3, look: Vector3, box: CFrame, size: Vector3): (Vector3, number)
	local half = size / 2
	local point = box.Position
	-- The first round finds the side of a big box that faces the line, and the second how far along the line that is.
	for _ = 1, 2 do
		local along = math.max((point - from):Dot(look), 0)
		local spot = box:PointToObjectSpace(from + look * along)
		point = box
			* Vector3.new(
				math.clamp(spot.X, -half.X, half.X),
				math.clamp(spot.Y, -half.Y, half.Y),
				math.clamp(spot.Z, -half.Z, half.Z)
			)
	end
	local way = point - from
	if way.Magnitude < 1e-3 then
		return point, 0
	end
	return point, math.deg(math.acos(math.clamp(way.Unit:Dot(look), -1, 1)))
end

-- Points spread through a mech's box. It is in sight if a line to any of them reaches the mech, so a thin post in front
-- of it doesn't hide it. None is right at the edge, where the ground under its feet would be in the way.
function Spotting.points(box: CFrame, size: Vector3): { Vector3 }
	local points: { Vector3 } = {}
	for x = -SPREAD, SPREAD, SPREAD do
		for y = -SPREAD, SPREAD, SPREAD do
			for z = -SPREAD, SPREAD, SPREAD do
				table.insert(points, box * Vector3.new(x * size.X, y * size.Y, z * size.Z))
			end
		end
	end
	return points
end

return Spotting
