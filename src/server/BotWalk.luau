--!strict
-- Walks a bot's mech through the hangar to a spot, and parks it there.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)

local BotWalk = {}

type Walk = {
	goal: CFrame,
	-- Seconds since it set off.
	time: number,
	-- Where it last got anywhere, and until when it goes around whatever is in its way.
	movedFrom: Vector3,
	movedAt: number,
	side: number,
	aroundUntil: number,
	closeSince: number?,
}

-- It slows down within this many studs of its spot, and is there within this many.
local SLOW, CLOSE = 60, 5
local SLOWEST = 0.15
-- A mech that moves less than this many studs in this many seconds is stuck.
local STUCK_STUDS, STUCK_AFTER = 8, 2
local GO_AROUND_FOR = 1.5
-- How long it turns to face the right way before it parks.
local TURN_TIME = 1.5

local walks: { [Model]: Walk } = {}

-- `goal` is where the middle of the mech ends up, and which way it faces.
function BotWalk.start(mech: Model, goal: CFrame)
	local root = mech.PrimaryPart
	assert(root, "The mech has no root")
	root.Anchored = false
	root:SetNetworkOwner(nil)
	walks[mech] = {
		goal = goal,
		time = 0,
		movedFrom = root.Position,
		movedAt = 0,
		side = 1,
		aroundUntil = 0,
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

local function step(mech: Model, walk: Walk, seconds: number)
	local root = mech.PrimaryPart
	if not root or not mech.Parent then
		walks[mech] = nil
		MechDrive.forget(mech)
		return
	end
	walk.time += seconds
	local now, position = walk.time, root.Position
	local way = walk.goal.Position - position
	way = Vector3.new(way.X, 0, way.Z)
	local distance = way.Magnitude
	if distance < CLOSE then
		local since = walk.closeSince or now
		walk.closeSince = since
		if now - since >= TURN_TIME then
			BotWalk.stop(mech)
		else
			MechDrive.step(mech, Vector3.zero, seconds, false, walk.goal.LookVector)
		end
		return
	end
	walk.closeSince = nil

	local toward = way.Unit
	if (position - walk.movedFrom).Magnitude > STUCK_STUDS then
		walk.movedFrom, walk.movedAt = position, now
	elseif now - walk.movedAt > STUCK_AFTER then
		walk.side = -walk.side
		walk.aroundUntil = now + GO_AROUND_FOR
		walk.movedFrom, walk.movedAt = position, now
	end
	local direction = toward * math.clamp(distance / SLOW, SLOWEST, 1)
	if now < walk.aroundUntil then
		direction = Vector3.new(-toward.Z, 0, toward.X) * walk.side * 0.9 - toward * 0.3
	end
	MechDrive.step(mech, direction, seconds, false, toward)
end

RunService.PreSimulation:Connect(function(seconds)
	for mech, walk in table.clone(walks) do
		step(mech, walk, seconds)
	end
end)

return BotWalk
