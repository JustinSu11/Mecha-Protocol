--!strict
-- Knows the ground of the arena as it stands now, so bots walk around ridges and wrecks instead of into them.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local WayGrid = require(script.Parent.WayGrid)

local ArenaWays = {}

-- The ground is measured in squares of this many studs.
local CELL = 80
-- Nothing in the arena is taller than this, and it ends this far under its floor.
local SKY, DEEPEST = 1700, -500
-- A box can't be cast farther than 1,024 studs at once, so there are several casts.
local ONE_CAST = 1000
-- How long to measure in one frame, in seconds.
local BUDGET = 0.002
-- Seconds until a mech looks where to go next, and until it plans its way again.
local LOOK_EVERY, PLAN_EVERY = 0.3, 3
-- It also plans again once its goal moved this many studs.
local GOAL_MOVED = 150

type Way = {
	goal: Vector3,
	spots: { WayGrid.Spot },
	-- How much room it has to each side on this way, in studs.
	half: number,
	index: number,
	planAt: number,
	lookAt: number,
	spot: Vector3?,
}

local grid: WayGrid.Grid? = nil
local surveys = 0
local ways: { [Model]: Way } = {}

local function rays(items: { Instance }): RaycastParams
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = items
	params.RespectCanCollide = true
	return params
end

-- The highest thing in a square around a place, or nothing.
local function top(at: Vector3, params: RaycastParams): RaycastResult?
	local box = Vector3.new(CELL, 1, CELL)
	for height = SKY, DEEPEST, -ONE_CAST do
		local down = Vector3.yAxis * -math.min(ONE_CAST, height - DEEPEST)
		local hit = workspace:Blockcast(CFrame.new(at + Vector3.yAxis * height), box, down, params)
		if hit then
			return hit
		end
	end
	return nil
end

local function measure(yard: Model, isCurrent: () -> boolean): WayGrid.Grid?
	local arena, ground = yard:FindFirstChild("Arena"), yard:FindFirstChild("Foundations")
	local apothem = yard:GetAttribute("ArenaApothem")
	assert(arena and ground and typeof(apothem) == "number", "The yard needs Arena, Foundations and ArenaApothem")
	local all, only = rays({ arena, ground, workspace.Terrain }), rays({ ground, workspace.Terrain })
	local middle = yard:GetPivot().Position
	local steps = math.ceil(apothem * 2 / CELL)
	local x, z = middle.X - steps * CELL / 2, middle.Z - steps * CELL / 2
	local heights: { number | false } = table.create(steps * steps, false)
	local started = os.clock()
	for row = 0, steps - 1 do
		for column = 0, steps - 1 do
			if os.clock() - started > BUDGET then
				RunService.Heartbeat:Wait()
				started = os.clock()
				if not isCurrent() then
					return nil
				end
			end
			local at = Vector3.new(x + (column + 0.5) * CELL, middle.Y, z + (row + 0.5) * CELL)
			if Vector3.new(at.X - middle.X, 0, at.Z - middle.Z).Magnitude > apothem then
				continue
			end
			local hit = top(at, all)
			local height: number | false = if hit then hit.Position.Y else false
			-- A wreck closes the square, unless a mech steps over what is there.
			if hit and hit.Instance:IsDescendantOf(arena) then
				local below = top(at, only)
				height = if below and hit.Position.Y - below.Position.Y <= MechDrive.STEP
					then below.Position.Y
					else false
			end
			heights[row * steps + column + 1] = height
		end
	end
	return WayGrid.new(steps, CELL, x, z, heights)
end

-- Measures the arena that stands now. Takes a few seconds, spread over many frames. Until then mechs go straight.
function ArenaWays.survey(yard: Model)
	surveys += 1
	local mine = surveys
	grid = nil
	table.clear(ways)
	task.spawn(function()
		local ok, found = pcall(measure, yard, function(): boolean
			return mine == surveys
		end)
		if not ok then
			warn(`Bots can't plan their ways: {found}`)
		elseif mine == surveys then
			grid = found
		end
	end)
end

function ArenaWays.forget(mech: Model)
	ways[mech] = nil
end

-- How far a mech reaches to each side, whichever way it turns, in studs.
local function halfOf(mech: Model): number
	local size = mech:GetExtentsSize()
	return math.max(size.X, size.Z) / 2
end

-- The next spot on the way to `goal`, or nothing when the mech can go straight there or nobody knows a way.
function ArenaWays.toward(mech: Model, from: Vector3, goal: Vector3, now: number): Vector3?
	local map = grid
	if not map or not WayGrid.isInside(map, from.X, from.Z) or not WayGrid.isInside(map, goal.X, goal.Z) then
		return nil
	end
	local old = ways[mech]
	if old and now < old.lookAt then
		return old.spot
	end
	local half = halfOf(mech)
	if WayGrid.isStraight(map, from.X, from.Z, goal.X, goal.Z, half) then
		ways[mech] = nil
		return nil
	end
	local way: Way
	if old and now < old.planAt and (old.goal - goal).Magnitude <= GOAL_MOVED then
		way = old
	else
		-- How many squares it wants around it. A mech that is too big for every way takes the widest one.
		local wanted = math.max(1, math.round(half / CELL + 0.5))
		local room = wanted
		local spots = WayGrid.find(map, from.X, from.Z, goal.X, goal.Z, room) or {}
		while #spots == 0 and room > 1 do
			room -= 1
			spots = WayGrid.find(map, from.X, from.Z, goal.X, goal.Z, room) or {}
		end
		-- Not all bots plan in the same frame.
		local planAt = now + PLAN_EVERY * (0.8 + 0.4 * math.random())
		way = {
			goal = goal,
			spots = spots,
			half = if room < wanted then (room - 0.5) * CELL else half,
			index = 1,
			planAt = planAt,
			lookAt = 0,
			spot = nil :: Vector3?,
		}
		ways[mech] = way
	end
	-- It cuts every corner that it can.
	local spots = way.spots
	while way.index < #spots do
		local ahead = spots[way.index + 1]
		local here = spots[way.index]
		local isThere = Vector3.new(here.x - from.X, 0, here.z - from.Z).Magnitude < CELL / 2
		if not isThere and not WayGrid.isStraight(map, from.X, from.Z, ahead.x, ahead.z, way.half) then
			break
		end
		way.index += 1
	end
	local spot = spots[way.index]
	way.lookAt = now + LOOK_EVERY
	-- From the last spot it is only a few steps to the goal.
	way.spot = if spot and way.index < #spots then Vector3.new(spot.x, goal.Y, spot.z) else nil
	return way.spot
end

return ArenaWays
