--!strict
-- How a bot gets around something in its way: it goes along the obstacle until the way to its goal is clear, and then
-- turns back. Wheels and tracks can't step aside as legs do, so they first back off while they turn. When both ways
-- around failed, as in a corner, it first backs out until there is room beside it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)

local Detour = {}

export type Detour = {
	-- The flat ways it drives along the obstacle, and out of a corner.
	along: Vector3,
	out: Vector3,
	-- Whether it backs out first, from where, how far it got, and when it last got farther.
	backs: boolean,
	from: Vector3,
	backed: number,
	backedAt: number,
	turned: boolean,
	lasts: number,
	endsAt: number,
}

-- How far ahead a bot looks for something in its way, and the room it wants on each side, in studs.
local LOOK, ROOM = 200, 5
-- Roblox throws an error for a shape cast of more than 1,024 studs, and then none of the bots move.
local LONGEST_CAST = 1000
-- It never backs out farther than this many studs in one go. A bot once backed 2,000 studs along the edge of the arena.
-- Where it comes to a stop counts, and that takes a mech about this many seconds.
local MOST, STOPS_IN = 300, 0.4
-- It backs out while something stands closer than this many studs beside it, measured from its side.
local BESIDE = 30
-- It can't back out any farther when it doesn't get this many studs in this many seconds.
local BACKING, BACKING_AFTER = 2, 1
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
	local reach = math.min(distance, LOOK + (further or 0), LONGEST_CAST)
	return workspace:Blockcast(from, size, toward * reach, params) == nil
end

-- `side` is 1 or -1, for the two ways around. `failed` is the try before, if that one gave up.
function Detour.start(mech: Model, root: BasePart, toward: Vector3, side: number, now: number, failed: Detour?): Detour
	local lasts = if failed then math.min(failed.lasts * 2, LONGEST) else SHORTEST
	return {
		along = Vector3.new(-toward.Z, 0, toward.X) * side,
		out = -toward,
		-- Only once both ways failed, because backing out takes it away from its goal. The try after that goes from there.
		backs = failed ~= nil and failed.lasts > SHORTEST and not failed.backs,
		from = root.Position,
		backed = 0,
		backedAt = now,
		turned = not Detour.needed(mech),
		lasts = lasts,
		endsAt = now + lasts,
	}
end

-- Whether it has to back out more, because something stands right beside it on the way along the obstacle. It stops when
-- it can't get any farther, for example with something behind it, and tries to squeeze along after all.
local function backsOut(detour: Detour, mech: Model, root: BasePart, backed: number, now: number): boolean
	local stopsAt = backed + root.AssemblyLinearVelocity:Dot(detour.out) * STOPS_IN
	if not detour.backs or stopsAt >= MOST then
		return false
	end
	local size = mech:GetExtentsSize()
	local isOpen = Detour.isClear(mech, root, detour.along, math.max(size.X, size.Z) / 2 + BESIDE)
	if isOpen or backed > detour.backed + BACKING then
		detour.backed, detour.backedAt = backed, now
	end
	return not isOpen and now - detour.backedAt < BACKING_AFTER
end

-- Which way to go and to face now, or nothing once it is past the obstacle or gave up. The last one says whether it is
-- past it. `toward` is the way to its goal at `distance`, and `target` the mech it is after.
function Detour.step(
	detour: Detour,
	mech: Model,
	root: BasePart,
	toward: Vector3,
	distance: number,
	now: number,
	target: Model?
): (Vector3?, Vector3?, boolean)
	-- It still has to see the obstacle from however far it backed out.
	local backed = if detour.backs then math.max((root.Position - detour.from):Dot(detour.out), 0) else 0
	local isClear = Detour.isClear(mech, root, toward, distance, target, backed)
	if now >= detour.endsAt or (isClear and detour.turned) then
		return nil, nil, isClear
	elseif backsOut(detour, mech, root, backed, now) then
		-- Backwards, so wheels and tracks don't have to turn around in there. The time for this side starts after that.
		detour.endsAt = now + detour.lasts
		return detour.out, -detour.out, isClear
	end
	detour.turned = detour.turned or root.CFrame.LookVector:Dot(detour.along) >= TURNED
	if not detour.turned then
		return -detour.along, detour.along, isClear
	end
	return detour.along, detour.along, isClear
end

return Detour
