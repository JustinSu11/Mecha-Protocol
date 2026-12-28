--!strict
-- Walks a bot's mech through the hangar to a spot, and parks it there.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local Pace = require(ReplicatedStorage.Shared.Pace)
local BotBrain = require(script.Parent.BotBrain)
local Detour = require(script.Parent.Detour)

local BotWalk = {}

-- The share of its speed a mech uses in there, so it still parks and gets around things in the space it has.
BotWalk.SHARE = 1 / Pace

type Walk = {
	goal: CFrame,
	-- Where it goes first, in order.
	via: { Vector3 },
	-- The closest it has been to where it is going now, and when that was.
	closest: number,
	closestAt: number,
	-- Seconds since it set off.
	time: number,
	-- Where it last got anywhere, and until when it goes around whatever is in its way.
	movedFrom: Vector3,
	movedAt: number,
	side: number,
	aroundUntil: number,
	-- How it gets around that, when something stands in its way.
	detour: Detour.Detour?,
	closeSince: number?,
}

-- It slows down within this many studs of its spot, and is there within this many.
local SLOW, CLOSE = 60, 5
local SLOWEST = 0.15
-- On the way it only has to pass within this many studs of a spot, and doesn't slow down as much.
local PASS, PASS_SLOWEST = 10, 0.4
-- A mech that moves less than this many studs in this many seconds is stuck.
local STUCK_STUDS, STUCK_AFTER = 8, 2
local GO_AROUND_FOR = 1.5
-- One that gets less than `STUCK_STUDS` closer in this many seconds won't make it, however much it moves.
local LOST_AFTER = 8
-- Wheels and tracks have to back off and turn before they get around something, so they get longer.
local LOST_DRIVING = 14
-- How long it turns to face the right way before it parks.
local TURN_TIME = 1.5

local walks: { [Model]: Walk } = {}

-- `goal` is where the middle of the mech ends up, and which way it faces. It passes the spots in `via` first.
function BotWalk.start(mech: Model, goal: CFrame, via: { Vector3 }?)
	local root = mech.PrimaryPart
	assert(root, "The mech has no root")
	root.Anchored = false
	root:SetNetworkOwner(nil)
	walks[mech] = {
		goal = goal,
		via = if via then table.clone(via) else {},
		closest = math.huge,
		closestAt = 0,
		time = 0,
		movedFrom = root.Position,
		movedAt = 0,
		side = 1,
		aroundUntil = 0,
		detour = nil,
		closeSince = nil,
	}
end

-- Parks the mech where it is. Call it before something else moves or destroys the mech.
function BotWalk.stop(mech: Model)
	if walks[mech] then
		walks[mech] = nil
		MechDrive.forget(mech)
		local root = mech.PrimaryPart
		if root then
			root.Anchored = true
		end
	end
end

-- Whether a mech has been trying for so long that something must block its way.
function BotWalk.isLost(mech: Model): boolean
	local walk = walks[mech]
	return walk ~= nil and walk.time - walk.closestAt > (if Detour.needed(mech) then LOST_DRIVING else LOST_AFTER)
end

-- Goes `direction` at its share of the speed. Its thrusters fire by themselves and come on top, so it steers that much less.
local function drive(mech: Model, root: BasePart, direction: Vector3, seconds: number, facing: Vector3)
	local speed, thrust = mech:GetAttribute("Speed"), mech:GetAttribute("PushAhead")
	assert(typeof(speed) == "number" and typeof(thrust) == "number", "Missing mech attribute Speed or PushAhead")
	local ahead = if direction.Magnitude > 0 then math.max(direction.Unit:Dot(root.CFrame.LookVector), 0) else 0
	MechDrive.step(mech, direction * BotWalk.SHARE * BotBrain.ease(speed, thrust * ahead), seconds, facing)
end

local function step(mech: Model, walk: Walk, seconds: number)
	local root = mech.PrimaryPart
	if not root or not mech.Parent then
		walks[mech] = nil
		MechDrive.forget(mech)
		return
	end
	walk.time += seconds
	-- One that rolled over in a turn gets up as soon as it can.
	MechDrive.getUp(mech)
	local now, position = walk.time, root.Position
	local passing = walk.via[1]
	local way = (passing or walk.goal.Position) - position
	way = Vector3.new(way.X, 0, way.Z)
	local distance = way.Magnitude
	if passing and distance < PASS then
		table.remove(walk.via, 1)
		walk.closest, walk.closestAt = math.huge, now
		return
	end
	if distance < walk.closest - STUCK_STUDS then
		walk.closest, walk.closestAt = distance, now
	end
	if distance < CLOSE then
		walk.closestAt = now
		local since = walk.closeSince or now
		walk.closeSince = since
		if now - since >= TURN_TIME then
			BotWalk.stop(mech)
		else
			MechDrive.step(mech, Vector3.zero, seconds, walk.goal.LookVector)
		end
		return
	end
	walk.closeSince = nil

	local toward = way.Unit
	if (position - walk.movedFrom).Magnitude > STUCK_STUDS then
		walk.movedFrom, walk.movedAt = position, now
	elseif now - walk.movedAt > STUCK_AFTER then
		walk.side = -walk.side
		if not Detour.isClear(mech, root, toward, distance) then
			walk.detour = Detour.start(mech, root, toward, walk.side, now, walk.detour)
		else
			walk.aroundUntil = now + GO_AROUND_FOR
		end
		walk.movedFrom, walk.movedAt = position, now
	end
	local detour = walk.detour
	if detour then
		local along, facing = Detour.step(detour, mech, root, toward, distance, now)
		if along and facing then
			drive(mech, root, along, seconds, facing)
			return
		end
		walk.detour = nil
	end
	local direction = toward * math.clamp(distance / SLOW, if passing then PASS_SLOWEST else SLOWEST, 1)
	if now < walk.aroundUntil then
		direction = Vector3.new(-toward.Z, 0, toward.X) * walk.side * 0.9 - toward * 0.3
	end
	drive(mech, root, direction, seconds, toward)
end

RunService.PreSimulation:Connect(function(seconds)
	for mech, walk in table.clone(walks) do
		step(mech, walk, seconds)
	end
end)

return BotWalk
