--!strict
-- How a bot on wheels or tracks gets around something in its way. It can't step aside as legs do, so it backs off while
-- it turns, drives along the obstacle until the way to its goal is clear, and then turns back.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)

local Detour = {}

export type Detour = {
	-- The flat way it drives along the obstacle.
	along: Vector3,
	turned: boolean,
	endsAt: number,
}

-- How far ahead a bot looks for something in its way, and the room it wants on each side, in studs.
local LOOK, ROOM = 120, 5
-- It stops backing off once this much of the way it points is along the obstacle.
local TURNED = 0.7
-- It gives up on a side after this many seconds.
local LONGEST = 6

-- Whether it steers like a vehicle, which can't move sideways.
function Detour.needed(mech: Model): boolean
	local steer = mech:GetAttribute("Steer")
	return steer == "car" or steer == "tank"
end

-- Whether the mech fits through on its way `toward` a goal at `distance`. Bumps it can drive over don't count, and
-- neither does `target`, the mech it is after.
function Detour.isClear(mech: Model, root: BasePart, toward: Vector3, distance: number, target: Model?): boolean
	local height = mech:GetAttribute("Height")
	assert(typeof(height) == "number", "Missing mech attribute Height")
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = if target then { mech, target } else { mech }
	params.RespectCanCollide = true
	params.CollisionGroup = "Mechs"
	-- From just above the tallest step up to its middle. The box is thin, because a cast misses what it already touches.
	local tall = math.max(height - MechDrive.STEP - 1, 1)
	local size = Vector3.new(mech:GetExtentsSize().X + ROOM * 2, tall, 1)
	local from = CFrame.lookAlong(root.Position - Vector3.yAxis * tall / 2, toward)
	return workspace:Blockcast(from, size, toward * math.min(distance, LOOK), params) == nil
end

-- `side` is 1 or -1, for the two ways around.
function Detour.start(toward: Vector3, side: number, now: number): Detour
	return { along = Vector3.new(-toward.Z, 0, toward.X) * side, turned = false, endsAt = now + LONGEST }
end

-- Which way to go and to face now, or nothing once it is past the obstacle or gave up.
function Detour.step(detour: Detour, look: Vector3, isClear: boolean, now: number): (Vector3?, Vector3?)
	if now >= detour.endsAt then
		return nil, nil
	end
	detour.turned = detour.turned or look:Dot(detour.along) >= TURNED
	if not detour.turned then
		return -detour.along, detour.along
	elseif isClear then
		return nil, nil
	end
	return detour.along, detour.along
end

return Detour
