--!strict
-- Knows the ground of the arena as it stands now, so bots walk around ridges and wrecks instead of into them.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local WayGrid = require(script.Parent.WayGrid)

local ArenaWays = {}
ArenaWays.rooms = {} :: { [Model]: string }
-- One line for each map that was measured and each way that was planned.
ArenaWays.notes = {} :: { string }

-- The ground is measured in this many squares from one side to the other. In an arena of 6,400 studs they are 20 studs
-- wide. Mechs reach 30 to 60 studs to each side, and many ways between the wrecks are hardly wider, so bigger squares close
-- most of them. A wider arena has wider ways, and more squares would take too long.
local STEPS = 320
-- Nothing in the arena is taller than this, its ground ends this far under its floor, and what stands in it reaches no
-- deeper than the last number.
local SKY, DEEPEST, ROOTS = 1700, -500, -900
-- A box can't be cast farther than 1,024 studs at once, so there are several casts.
local ONE_CAST = 1000
-- How long to measure in one frame before a match, and to plan ways in one frame of it, in seconds.
local MEASURING, PLANNING = 0.004, 0.002
-- A wreck that hangs high enough is a way through. There is a map for mechs up to each of these heights in studs, the last
-- one for the tallest that can be built.
local TALL = { 110, 220, 330 }
-- What a mech needs over its head, in studs.
local HEADROOM = 10
-- Seconds until a mech looks where to go next, and until it may plan its way again.
local LOOK_EVERY, PLAN_AFTER = 0.3, 1
-- It plans again once its goal moved this many studs, or this share of the way that is left.
local GOAL_MOVED, GOAL_SHARE = 150, 0.15
-- A mech goes on while its new way is planned, so it can be past the first few spots by then.
local PASSED = 15

type Way = {
	goal: Vector3,
	-- Empty when nobody knows a way.
	spots: { WayGrid.Spot },
	index: number,
	planAt: number,
	lookAt: number,
	spot: Vector3?,
}

-- One for each of the heights in TALL, or nothing while the arena is being measured.
local grids: { WayGrid.Grid }? = nil
local surveys = 0
local ways: { [Model]: Way } = {}
-- Mechs that wait for a new way, and where they are and want to go. They get it one after another.
type Plan = { from: Vector3, goal: Vector3, room: number, askedAt: number }
local plans: { [Model]: Plan } = {}
local waiting: { Model } = {}
local isPlanning = false

local function rays(items: { Instance }): RaycastParams
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = items
	params.RespectCanCollide = true
	return params
end

-- The highest thing in a square around a place, or nothing.
local function top(at: Vector3, params: RaycastParams, cell: number): RaycastResult?
	local box = Vector3.new(cell, 1, cell)
	for height = SKY, DEEPEST, -ONE_CAST do
		local down = Vector3.yAxis * -math.min(ONE_CAST, height - DEEPEST)
		local hit = workspace:Blockcast(CFrame.new(at + Vector3.yAxis * height), box, down, params)
		if hit then
			return hit
		end
	end
	return nil
end

-- The lowest underside in a square around a place. What stands in the ground has it below the ground.
local function underside(at: Vector3, params: RaycastParams, cell: number): RaycastResult?
	local box = Vector3.new(cell, 1, cell)
	for height = ROOTS, SKY, ONE_CAST do
		local up = Vector3.yAxis * math.min(ONE_CAST, SKY - height)
		local hit = workspace:Blockcast(CFrame.new(at + Vector3.yAxis * height), box, up, params)
		if hit then
			return hit
		end
	end
	return nil
end

-- Waits for the next frame once this one took its share of time.
local function restAfter(seconds: number): (() -> (), () -> (number, number))
	local started = os.clock()
	local busy, longest = 0, 0
	return function()
		local took = os.clock() - started
		if took > seconds then
			busy += took
			longest = math.max(longest, took)
			RunService.Heartbeat:Wait()
			started = os.clock()
		end
	end, function(): (number, number)
		return busy + os.clock() - started, longest
	end
end

local function measure(yard: Model, isCurrent: () -> boolean): { WayGrid.Grid }?
	local arena, ground = yard:FindFirstChild("Arena"), yard:FindFirstChild("Foundations")
	local apothem = yard:GetAttribute("ArenaApothem")
	assert(arena and ground and typeof(apothem) == "number", "The yard needs Arena, Foundations and ArenaApothem")
	local all, only = rays({ arena, ground, workspace.Terrain }), rays({ ground, workspace.Terrain })
	local wrecks = rays({ arena })
	-- Every map of the rotation stands at a place of its own.
	local mark = arena:GetAttribute("Middle")
	local middle = if typeof(mark) == "Vector3" then mark else yard:GetPivot().Position
	local cell = apothem * 2 / STEPS
	local x, z = middle.X - apothem, middle.Z - apothem
	local heights: { number | false } = table.create(STEPS * STEPS, false)
	local roofs = table.create(STEPS * STEPS, math.huge)
	local rest, spent = restAfter(MEASURING)
	local began = os.clock()
	for row = 0, STEPS - 1 do
		if not isCurrent() then
			return nil
		end
		for column = 0, STEPS - 1 do
			rest()
			local at = Vector3.new(x + (column + 0.5) * cell, middle.Y, z + (row + 0.5) * cell)
			if Vector3.new(at.X - middle.X, 0, at.Z - middle.Z).Magnitude > apothem then
				continue
			end
			local hit = top(at, all, cell)
			local height: number | false = if hit then hit.Position.Y else false
			local index = row * STEPS + column + 1
			if hit and hit.Instance:IsDescendantOf(arena) then
				local below = top(at, only, cell)
				height = if below then below.Position.Y else false
				-- A mech steps over what is low, and else it needs room under the wreck.
				if below and hit.Position.Y - below.Position.Y > MechDrive.STEP then
					local roof = underside(at, wrecks, cell)
					roofs[index] = if roof then roof.Position.Y - below.Position.Y - HEADROOM else 0
				end
			end
			heights[index] = height
		end
	end
	local list = {}
	for _, tall in TALL do
		table.insert(list, WayGrid.new(STEPS, cell, x, z, heights, roofs, tall, rest))
	end
	local busy, longest = spent()
	table.insert(
		ArenaWays.notes,
		string.format(
			"measured %d steps in %.1f s, %.2f s busy, longest frame %.1f ms",
			STEPS,
			os.clock() - began,
			busy,
			longest * 1000
		)
	)
	return if isCurrent() then list else nil
end

-- Measures the arena that stands now. Takes a few seconds, spread over many frames. Until then mechs go straight.
function ArenaWays.survey(yard: Model)
	surveys += 1
	local mine = surveys
	grids = nil
	table.clear(ways)
	table.clear(plans)
	task.spawn(function()
		local ok, found = pcall(measure, yard, function(): boolean
			return mine == surveys
		end)
		if not ok then
			warn(`Bots can't plan their ways: {found}`)
		elseif mine == surveys then
			grids = found
		end
	end)
end

-- Only for a test in a local copy: the ground in squares of `cell` studs. For each, the top of the ground and of what
-- stands on it, and how much room is under that. "x" is no ground, and "-" is nothing on it.
function ArenaWays.dump(yard: Model, cell: number): { string }
	local arena, ground = yard:FindFirstChild("Arena"), yard:FindFirstChild("Foundations")
	local apothem = yard:GetAttribute("ArenaApothem")
	assert(arena and ground and typeof(apothem) == "number", "The yard needs Arena, Foundations and ArenaApothem")
	local all, only = rays({ arena, ground, workspace.Terrain }), rays({ ground, workspace.Terrain })
	local wrecks = rays({ arena })
	local mark = arena:GetAttribute("Middle")
	local middle = if typeof(mark) == "Vector3" then mark else yard:GetPivot().Position
	local steps = math.ceil(apothem * 2 / cell)
	local x, z = middle.X - steps * cell / 2, middle.Z - steps * cell / 2
	local lines = { `{steps} {cell} {x} {z} {middle.Y} {apothem}` }
	local started = os.clock()
	for row = 0, steps - 1 do
		local cells = table.create(steps, "x")
		for column = 0, steps - 1 do
			if os.clock() - started > 0.01 then
				RunService.Heartbeat:Wait()
				started = os.clock()
			end
			local at = Vector3.new(x + (column + 0.5) * cell, middle.Y, z + (row + 0.5) * cell)
			if Vector3.new(at.X - middle.X, 0, at.Z - middle.Z).Magnitude > apothem then
				continue
			end
			local hit = top(at, all, cell)
			if hit and hit.Instance:IsDescendantOf(arena) then
				local below = top(at, only, cell)
				local roof = underside(at, wrecks, cell)
				if below then
					local low = if roof then math.round(roof.Position.Y) else "-"
					cells[column + 1] = `{math.round(below.Position.Y)}/{math.round(hit.Position.Y)}/{low}`
				end
			elseif hit then
				cells[column + 1] = tostring(math.round(hit.Position.Y))
			end
		end
		table.insert(lines, table.concat(cells, ","))
	end
	return lines
end

function ArenaWays.forget(mech: Model)
	ways[mech] = nil
	plans[mech] = nil
end

-- The map for a mech of this size.
local function mapFor(size: Vector3): WayGrid.Grid?
	if not grids then
		return nil
	end
	for index, tall in TALL do
		if size.Y <= tall then
			return grids[index]
		end
	end
	return grids[#TALL]
end

-- The spot to start a new way from: the closest of its first ones.
local function startOf(spots: { WayGrid.Spot }, at: Vector3): number
	local best, least = 1, math.huge
	for index = 1, math.min(PASSED, #spots) do
		local far = Vector3.new(spots[index].x - at.X, 0, spots[index].z - at.Z).Magnitude
		if far < least then
			best, least = index, far
		end
	end
	return best
end

-- Plans the ways that mechs wait for, a little in every frame.
local function planAll()
	local rest, spent = restAfter(PLANNING)
	while #waiting > 0 do
		local mech = table.remove(waiting, 1) :: Model
		local plan = plans[mech]
		if not plan then
			continue
		end
		local map = mapFor(mech:GetExtentsSize())
		local before = spent()
		local from, goal = plan.from, plan.goal
		local spots = map and WayGrid.find(map, from.X, from.Z, goal.X, goal.Z, plan.room, rest) or {}
		local root = mech.PrimaryPart
		local after, longest = spent()
		table.insert(
			ArenaWays.notes,
			string.format(
				"%.1f way of %d studs: %d spots, %.1f ms busy, waited %.2f s, %d in line, longest frame %.1f ms, moved %d",
				os.clock(),
				(goal - from).Magnitude,
				#spots,
				(after - before) * 1000,
				os.clock() - plan.askedAt,
				#waiting,
				longest * 1000,
				if root then (root.Position - from).Magnitude else -1
			)
		)
		ArenaWays.rooms[mech] = `{plan.room}/{#spots}`
		-- The mech can be gone by now, or the arena.
		if plans[mech] == plan then
			plans[mech] = nil
			ways[mech] = {
				goal = goal,
				spots = spots,
				index = startOf(spots, if root then root.Position else from),
				planAt = os.clock() + PLAN_AFTER,
				lookAt = 0,
				spot = nil,
			}
		end
	end
end

local function plan(mech: Model, from: Vector3, goal: Vector3, room: number)
	plans[mech] = { from = from, goal = goal, room = room, askedAt = os.clock() }
	table.insert(waiting, mech)
	if isPlanning then
		return
	end
	isPlanning = true
	task.spawn(function()
		local ok, problem = pcall(planAll)
		isPlanning = false
		if not ok then
			table.clear(plans)
			table.clear(waiting)
			warn(`Bots can't plan their ways: {problem}`)
		end
	end)
end

-- Whether a mech needs a new way: it has none, its goal moved, or something pushed it off its way.
local function needsPlan(map: WayGrid.Grid, way: Way?, from: Vector3, goal: Vector3, room: number, now: number): boolean
	if not way then
		return true
	elseif now < way.planAt then
		return false
	end
	local spot = way.spots[way.index]
	return not spot
		or (way.goal - goal).Magnitude > math.max(GOAL_MOVED, (goal - from).Magnitude * GOAL_SHARE)
		or not WayGrid.isStraight(map, from.X, from.Z, spot.x, spot.z, math.min(room, spot.room))
end

-- The next spot on the way to `goal`, or nothing when the mech can go straight there or nobody knows a way.
function ArenaWays.toward(mech: Model, from: Vector3, goal: Vector3, now: number): Vector3?
	local old = ways[mech]
	if old and now < old.lookAt then
		return old.spot
	end
	local size = mech:GetExtentsSize()
	local map = mapFor(size)
	if not map or not WayGrid.isInside(map, from.X, from.Z) or not WayGrid.isInside(map, goal.X, goal.Z) then
		return nil
	end
	-- How far it reaches to each side, whichever way it turns.
	local room = WayGrid.roomFor(map, math.max(size.X, size.Z) / 2)
	if WayGrid.isStraight(map, from.X, from.Z, goal.X, goal.Z, room) then
		ArenaWays.forget(mech)
		return nil
	end
	if not plans[mech] and needsPlan(map, old, from, goal, room, now) then
		plan(mech, from, goal, room)
	end
	local way = ways[mech]
	if not way then
		return nil
	end
	-- It is at a spot from one square away, and cuts every corner that it can. Between two spots it can be up to a square
	-- closer to a wreck than on them, so where it only just fits, it goes from spot to spot.
	local spots = way.spots
	while way.index < #spots do
		local here, ahead = spots[way.index], spots[way.index + 1]
		local isThere = Vector3.new(here.x - from.X, 0, here.z - from.Z).Magnitude < map.cell
		if not isThere and not WayGrid.isStraight(map, from.X, from.Z, ahead.x, ahead.z, room + 1) then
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
