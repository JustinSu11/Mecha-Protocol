--!strict
-- Finds room for a mech on the floor of a practice arena.
local ClearSpot = {}

-- A box to look for room in, such as a practice arena's zone.
export type Place = { CFrame: CFrame, Position: Vector3, Size: Vector3 }

-- Where a mech may stand, as shares of the practice arena's size from its middle, and the room it needs.
local SHARES = { 0, 0.25, -0.25 }
local ROOM = Vector3.new(80, 90, 80)
-- How far above the ground that room starts, and how uneven the ground may be.
local CLEARANCE, UNEVEN = 5, 5
-- How far above the expected floor `free` starts to look for it, and the room it leaves on each side of a mech.
local LOOK_FROM, GAP = 300, 20

-- The first spot on the floor with nothing in the way, such as scrap or another mech. A mech that sticks out `beyond` the
-- room above on each side needs that much more.
function ClearSpot.find(zone: Place, beyond: number): Vector3
	local room = ROOM + Vector3.one * 2 * beyond
	local mechs = workspace:FindFirstChild("Mechs")
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = if mechs then { mechs } else {}
	params.RespectCanCollide = true
	params.CollisionGroup = "Mechs"
	local spots: { Vector3 } = {}
	local lowest = math.huge
	for _, x in SHARES do
		for _, z in SHARES do
			local from = (zone.CFrame * CFrame.new(x * zone.Size.X, 0, z * zone.Size.Z)).Position
			local hit = workspace:Raycast(from, Vector3.yAxis * -zone.Size.Y, params)
			if hit then
				table.insert(spots, hit.Position)
				lowest = math.min(lowest, hit.Position.Y)
			end
		end
	end
	local overlap = OverlapParams.new()
	overlap.RespectCanCollide = true
	for _, spot in spots do
		local middle = zone.CFrame.Rotation + spot + Vector3.yAxis * (CLEARANCE + room.Y / 2)
		if spot.Y < lowest + UNEVEN and #workspace:GetPartBoundsInBox(middle, room, overlap) == 0 then
			return spot
		end
	end
	return spots[1] or zone.Position - Vector3.yAxis * (zone.Size.Y / 2)
end

-- The floor at `at`, if a mech of this size can stand there: on level ground, with nothing in its way, such as cover
-- or another mech. `at` is at the height the floor should have, and its turn is the mech's.
function ClearSpot.free(at: CFrame, size: Vector3): Vector3?
	local mechs = workspace:FindFirstChild("Mechs")
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = if mechs then { mechs } else {}
	params.RespectCanCollide = true
	params.CollisionGroup = "Mechs"
	local hit = workspace:Raycast(at.Position + Vector3.yAxis * LOOK_FROM, Vector3.yAxis * -2 * LOOK_FROM, params)
	if not hit or math.abs(hit.Position.Y - at.Position.Y) > UNEVEN then
		return nil
	end
	local overlap = OverlapParams.new()
	overlap.RespectCanCollide = true
	local room = size + Vector3.new(GAP, 0, GAP) * 2
	local middle = at.Rotation + hit.Position + Vector3.yAxis * (CLEARANCE + room.Y / 2)
	return if #workspace:GetPartBoundsInBox(middle, room, overlap) == 0 then hit.Position else nil
end

return ClearSpot
