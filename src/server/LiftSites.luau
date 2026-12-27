--!strict
-- Finds every place in the arena where a lift can come up: level ground with nothing on it or above it.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Arenas = require(ReplicatedStorage.Shared.Arenas)

local LiftSites = {}

-- The least room between the middle of a lift and the hangar ring, so none comes up right outside an airlock.
local FROM_RING = 580
-- One random place is tried in each square of this size, in studs.
local STEP = 225
-- Free ground around the lift, and how much the ground may rise or fall under it.
local MARGIN = 10
local UNEVEN = 4
-- How far apart the rays are that feel for the ground.
local FEEL = 30
-- Nothing in the arena is taller than this, or deeper than that.
local SKY = 1700
local DEEPEST = 500
-- A lift faces the middle of the arena, give or take this many radians.
local TURN = 0.8
-- The map marks level ground it keeps free for a lift with parts that have this tag. With this attribute the lift faces the
-- same way as the part, because the map knows where the view is best.
local PAD, FACES = "LiftPad", "Faces"
-- How long to work in one frame, in seconds. The whole search is about 3 seconds of work, and when every squad is ready
-- the break leaves it only 4 or 5 seconds. Nobody fights in a break, so it may take most of a frame.
local BUDGET = 0.012

local started = 0

-- Goes on in the next frame when this one has had its share.
local function rest()
	if os.clock() - started > BUDGET then
		RunService.Heartbeat:Wait()
		started = os.clock()
	end
end

-- The height of the ground under a lift, or nothing if it doesn't fit there.
local function level(frame: CFrame, half: Vector3, rays: RaycastParams): number?
	local across, along = math.ceil(half.X * 2 / FEEL), math.ceil(half.Z * 2 / FEEL)
	local low, high = math.huge, -math.huge
	-- A few rays rule out most places, so the rest are only for the good ones.
	for _, skip in { 4, 1 } do
		for a = 0, across, skip do
			for b = 0, along, skip do
				rest()
				local x, z = half.X * (2 * a / across - 1), half.Z * (2 * b / along - 1)
				local hit = workspace:Raycast(frame * Vector3.new(x, SKY, z), Vector3.yAxis * (-SKY - DEEPEST), rays)
				if not hit then
					return nil
				end
				local height = hit.Position.Y - frame.Y
				low = math.min(low, height)
				high = math.max(high, height)
				if high - low > UNEVEN then
					return nil
				end
			end
		end
	end
	return high
end

-- Thin things can stand between two rays. Slopes are left to the rays, because their boxes are bigger than they are. The way
-- up is free as high as the lift is wide, because no mech is taller than that.
local function isClear(frame: CFrame, half: Vector3, high: number, boxes: OverlapParams): boolean
	local size = Vector3.new(half.X * 2, half.X * 2, half.Z * 2)
	for _, item in workspace:GetPartBoundsInBox(frame * CFrame.new(0, high + 5 + half.X, 0), size, boxes) do
		if not item:IsA("WedgePart") then
			return false
		end
	end
	return true
end

-- `half` is half the size of a lift with its shaft, and `needed` is how many lifts there are. Takes a few seconds, spread over
-- many frames. Every place stands on the highest ground under it. The ones that the arena prepared come first, and the
-- second value is how many those are.
function LiftSites.find(yard: Model, half: Vector3, needed: number): ({ CFrame }, number)
	local apothem = yard:GetAttribute("ArenaApothem")
	assert(typeof(apothem) == "number", "Missing SoloYard.ArenaApothem")
	local arena, ground = yard:FindFirstChild("Arena"), yard:FindFirstChild("Foundations")
	assert(arena and ground, "The yard needs an Arena and Foundations")
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	rays.FilterDescendantsInstances = { arena, ground, workspace.Terrain }
	-- A random place has to be on the ground. Lifts once came up on the back of the fallen giant.
	local groundRays = RaycastParams.new()
	groundRays.FilterType = Enum.RaycastFilterType.Include
	groundRays.FilterDescendantsInstances = { ground, workspace.Terrain }
	local boxes = OverlapParams.new()
	boxes.FilterType = Enum.RaycastFilterType.Include
	boxes.FilterDescendantsInstances = { arena }

	local room = half + Vector3.new(MARGIN, 0, MARGIN)
	local reach = apothem - FROM_RING
	local middle = Arenas.frame(yard)
	local random = Random.new()
	local prepared: { CFrame }, others: { CFrame } = {}, {}
	started = os.clock()
	local function try(into: { CFrame }, x: number, z: number, turn: number, feel: RaycastParams)
		local frame = middle * CFrame.new(x, 0, z) * CFrame.Angles(0, turn, 0)
		local high = level(frame, room, feel)
		if high and isClear(frame, room, high, boxes) then
			table.insert(into, frame * CFrame.new(0, high, 0))
		end
	end
	-- Most of the ground rolls, so a random place is rarely level. The marked ones are only just big enough for a lift
	-- that stands square on them.
	for _, pad in CollectionService:GetTagged(PAD) do
		if pad:IsA("BasePart") and pad:IsDescendantOf(arena) then
			local offset = middle:ToObjectSpace(pad.CFrame)
			if offset.X ^ 2 + offset.Z ^ 2 <= reach * reach then
				local yaw = math.atan2(-offset.LookVector.X, -offset.LookVector.Z)
				local faces = pad:GetAttribute(FACES)
				local quarters = if faces then 0 else math.round((math.atan2(offset.X, offset.Z) - yaw) / (math.pi / 2))
				try(if faces then prepared else others, offset.X, offset.Z, yaw + quarters * math.pi / 2, rays)
			end
		end
	end
	-- A map that says which way its lifts face has built something to see in front of each, and a steel frame around it. A lift
	-- on a random place beside that came up half on the frame, with its back to the view.
	if #prepared >= needed then
		return prepared, #prepared
	end
	for column = -reach, reach, STEP do
		for row = -reach, reach, STEP do
			local x, z = column + random:NextNumber(0, STEP), row + random:NextNumber(0, STEP)
			if x * x + z * z > reach * reach then
				continue
			end
			try(others, x, z, math.atan2(x, z) + random:NextNumber(-TURN, TURN), groundRays)
		end
	end
	local marked = #prepared
	table.move(others, 1, #others, marked + 1, prepared)
	return prepared, marked
end

return LiftSites
