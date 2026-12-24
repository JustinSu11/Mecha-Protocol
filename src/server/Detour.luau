--!strict
-- How a bot gets around something in its way: it goes along the obstacle until the way to its goal is clear, and then
-- turns back. Wheels and tracks can't step aside as legs do, so they first back off while they turn. In a corner with
-- something on that side too, it first backs out.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)

local Detour = {}

export type Detour = {
	-- The flat ways it drives along the obstacle, and out of a corner.
	along: Vector3,
	out: Vector3,
	from: Vector3,
	turned: boolean,
	lasts: number,
	endsAt: number,
}

-- How far ahead a bot looks for something in its way, and the room it wants on each side, in studs.
local LOOK, ROOM = 200, 5
-- It backs out while something stands closer than this many studs beside it, measured from its side.
local BESIDE = 30
-- It stops backing off once this much of the way it points is along the obstacle.
local TURNED = 0.7
-- It gives up on a side after this many seconds, and stays twice as long on the next one, up to the longest.
local SHORTEST, LONGEST = 6, 24

-- Whether it steers like a vehicle, which can't move sideways.
function Detour.needed(mech: Model): boolean
	local steer = mech:GetAttribute("Steer")
	return steer == "car" or steer == "tank"
end

-- Whether the mech fits through on its way `toward` a goal at `distance`. Bumps it can drive over don't count, and
-- neither does `target`, the mech it is after. It looks `further` than usual by that many studs.
function Detour.isClear(
	mech: Model,
	root: BasePart,
	toward: Vector3,
	distance: number,
	target: Model?,
	further: number?
): boolean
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
	return workspace:Blockcast(from, size, toward * math.min(distance, LOOK + (further or 0)), params) == nil
end

-- Whether the way to its goal is clear again. It still has to see the obstacle from however far it backed out.
function Detour.isPast(
	detour: Detour,
	mech: Model,
	root: BasePart,
	toward: Vector3,
	distance: number,
	target: Model?
): boolean
	local backed = math.max((root.Position - detour.from):Dot(detour.out), 0)
	return Detour.isClear(mech, root, toward, distance, target, backed)
end

-- Whether nothing stands right beside the mech on the way it wants to go along the obstacle.
function Detour.isOpen(detour: Detour, mech: Model, root: BasePart): boolean
	local size = mech:GetExtentsSize()
	return Detour.isClear(mech, root, detour.along, math.max(size.X, size.Z) / 2 + BESIDE)
end

-- `side` is 1 or -1, for the two ways around. `failed` is the try before, if that one gave up.
function Detour.start(mech: Model, root: BasePart, toward: Vector3, side: number, now: number, failed: Detour?): Detour
	local lasts = if failed then math.min(failed.lasts * 2, LONGEST) else SHORTEST
	return {
		along = Vector3.new(-toward.Z, 0, toward.X) * side,
		out = -toward,
		from = root.Position,
		turned = not Detour.needed(mech),
		lasts = lasts,
		endsAt = now + lasts,
	}
end

-- Which way to go and to face now, or nothing once it is past the obstacle or gave up. `isClear` is about the way to its
-- goal, `isOpen` about the way along the obstacle.
function Detour.step(
	detour: Detour,
	look: Vector3,
	isClear: boolean,
	isOpen: boolean,
	now: number
): (Vector3?, Vector3?)
	if now >= detour.endsAt then
		return nil, nil
	end
	if isClear and detour.turned then
		return nil, nil
	elseif not isOpen then
		-- Backwards, so wheels and tracks don't have to turn around in there. The time for this side starts after that.
		detour.endsAt = now + detour.lasts
		return detour.out, -detour.out
	end
	detour.turned = detour.turned or look:Dot(detour.along) >= TURNED
	if not detour.turned then
		return -detour.along, detour.along
	end
	return detour.along, detour.along
end

return Detour
