--!strict
-- The closing circle of a fight in the world: it plans it, publishes it and drains the mechs outside. The rules are in
-- ArenaClose.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ArenaClose = require(ReplicatedStorage.Shared.ArenaClose)
local MechHealth = require(script.Parent.MechHealth)

local ArenaStorm = {}

-- A bot that was outside walks this far in before it fights on, so it doesn't step in and out along the edge.
local BACK_IN = 150

local arena: ArenaClose.Circle? = nil
local height = 0
local state: Instance? = nil
local plan: ArenaClose.Plan? = nil
local radius = 0
-- Whether this fight has had its one chance to start the circle.
local decided = false
-- Seconds each mech has been outside and not yet paid for.
local outside: { [Model]: number } = {}

local function flat(at: Vector3): ArenaClose.Spot
	return { x = at.X, z = at.Z }
end

local function middleOf(mech: Model): Vector3
	local frame = mech:GetBoundingBox()
	return frame.Position
end

local function publish(name: string, value: any)
	if state then
		state:SetAttribute(name, value)
	end
end

-- Ends the circle, if there is one.
function ArenaStorm.stop()
	plan, decided = nil, false
	for mech in outside do
		mech:SetAttribute("Outside", nil)
	end
	table.clear(outside)
	for _, name in { "CloseMiddle", "CloseStart", "CloseFinal", "CloseRadius", "CloseMovesAt" } do
		publish(name, nil)
	end
end

-- Call at the start of each fight, because the arena's middle can change between matches. `published` is MatchState.
function ArenaStorm.start(yard: Model, published: Instance)
	ArenaStorm.stop()
	local folder = yard:FindFirstChild("Arena")
	local marked = folder and folder:GetAttribute("Middle")
	local middle = if typeof(marked) == "Vector3" then marked else yard:GetPivot().Position
	local apothem = yard:GetAttribute("ArenaApothem")
	-- Without a size, nothing holds the circle inside the arena.
	arena = { middle = flat(middle), radius = if typeof(apothem) == "number" then apothem else math.huge }
	height, state = middle.Y, published
end

-- Call every moment of a fight, with the squads that still have a working mech, whether any of those are players, and
-- every working mech.
function ArenaStorm.step(timeLeft: number, seconds: number, squads: number, hasPlayers: boolean, mechs: { Model })
	if not arena or timeLeft > ArenaClose.BEGINS_AT then
		return
	end
	if not decided then
		decided = true
		-- A lone squad, or bots among themselves, have nobody to meet.
		if squads < 2 or not hasPlayers then
			return
		end
		local positions: { ArenaClose.Spot } = {}
		local slowest = math.huge
		for _, mech in mechs do
			table.insert(positions, flat(middleOf(mech)))
			local speed = mech:GetAttribute("Speed")
			slowest = math.min(slowest, if typeof(speed) == "number" then speed else 0)
		end
		local made = ArenaClose.plan(positions, slowest, arena)
		plan = made
		publish("CloseMiddle", Vector3.new(made.middle.x, height, made.middle.z))
		publish("CloseStart", made.start)
		publish("CloseFinal", made.final)
		publish("CloseMovesAt", workspace:GetServerTimeNow() + timeLeft - ArenaClose.MOVES_AT)
	end
	local now = plan
	if not now then
		return
	end
	radius = ArenaClose.radius(now, timeLeft)
	-- Once a second, like the clock. A screen that draws the wall works it out from the plan.
	publish("CloseRadius", math.ceil(ArenaClose.radius(now, math.ceil(timeLeft))))
	for _, mech in mechs do
		if ArenaClose.out(now, flat(middleOf(mech))) <= radius then
			if outside[mech] then
				outside[mech] = nil
				mech:SetAttribute("Outside", nil)
			end
			continue
		end
		local waited = (outside[mech] or 0) + seconds
		mech:SetAttribute("Outside", true)
		if waited >= 1 then
			waited -= 1
			MechHealth.wear(mech, ArenaClose.DRAIN)
		end
		outside[mech] = waited
	end
end

-- Where a bot has to walk before it fights on: toward the middle if it is outside, or `isReturning` and not well inside
-- yet. Nothing if it can carry on.
function ArenaStorm.way(mech: Model, isReturning: boolean): Vector3?
	if not plan then
		return nil
	end
	local at = middleOf(mech)
	local inside = radius - (if isReturning then math.min(BACK_IN, radius / 2) else 0)
	if ArenaClose.out(plan, flat(at)) <= inside then
		return nil
	end
	return Vector3.new(plan.middle.x, at.Y, plan.middle.z)
end

-- Whether a place is inside the circle, or there is none.
function ArenaStorm.holds(at: Vector3): boolean
	return plan == nil or ArenaClose.out(plan, flat(at)) <= radius
end

return ArenaStorm
