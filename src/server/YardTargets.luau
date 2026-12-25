--!strict
-- The practice targets in the hangar's yard, which everybody can hurt. The map marks where they stand with a part for
-- each in SoloYard.HangarRing.YardTargets. They only stand there: nothing drives them or fires their weapons.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local BotBuilds = require(script.Parent.BotBuilds)
local MechAssembly = require(script.Parent.MechAssembly)
local MechHealth = require(script.Parent.MechHealth)
local PracticeTarget = require(script.Parent.PracticeTarget)

local YardTargets = {}

-- Seconds between checks.
local TICK = 0.25
-- A destroyed target is back after this many seconds, and a hurt one is whole after this many without a hit.
local BACK_AFTER, QUIET_FOR = 8, 20
-- How far below a marker the floor is looked for, in studs.
local FLOOR_REACH = 500

-- A small car, a walker and a car with a plow, which has the most health. The markers get them in turn.
local KINDS = { BotBuilds.list[3], BotBuilds.list[1], BotBuilds.list[7] }

type Spot = {
	name: string,
	ground: CFrame,
	build: BotBuilds.Build,
	-- The one that stands there, and the next one while it waits for its place to be free.
	mech: Model?,
	next: Model?,
	-- When a destroyed one may come back.
	backAt: number,
}

-- Where the targets stand, on the floor.
local grounds: { Vector3 } = {}

function YardTargets.grounds(): { Vector3 }
	return grounds
end

-- Whether no mech reaches into the box. Other targets don't count, so ones that stand close never wait for each other.
local function isFree(frame: CFrame, size: Vector3): boolean
	local mechs = workspace:FindFirstChild("Mechs")
	if not mechs then
		return true
	end
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { mechs }
	for _, part in workspace:GetPartBoundsInBox(frame, size, params) do
		local mech: Instance = part
		while mech.Parent and mech.Parent ~= mechs do
			mech = mech.Parent
		end
		if mech:GetAttribute("Target") ~= true then
			return false
		end
	end
	return true
end

local function build(spot: Spot): Model
	local mech = MechAssembly.create(spot.build, spot.ground)
	mech.Name = spot.name
	local root = mech.PrimaryPart
	assert(root, "The mech has no root")
	-- Nothing pushes it away or knocks it over.
	root.Anchored = true
	return mech
end

local function stand(spot: Spot)
	local mech: Model = spot.next or build(spot)
	spot.next = mech
	if not isFree(mech:GetBoundingBox()) then
		return
	end
	spot.mech, spot.next = mech, nil
	-- A hit still asks MechDrive to tip it, which it remembers.
	mech.Destroying:Once(function()
		MechDrive.forget(mech)
	end)
	PracticeTarget.add(mech, spot.build, MechHealth.YARD, nil, function()
		spot.mech, spot.backAt = nil, os.clock() + BACK_AFTER
	end)
end

local function update(spot: Spot)
	local mech = spot.mech
	if not mech then
		if os.clock() >= spot.backAt then
			stand(spot)
		end
	elseif
		MechHealth.condition(mech) < 1
		and not MechHealth.hitSince(mech, os.clock() - QUIET_FOR)
		-- Parts that come back must not end up inside a mech either.
		and isFree(mech:GetBoundingBox())
	then
		-- More than enough of both to restore it at once.
		MechHealth.repair(mech, 1e5, 1e6)
		MechHealth.newFight(mech)
	end
end

-- The floor below the marker's middle, facing the way the marker looks.
local function groundOf(marker: BasePart, folder: Instance): CFrame?
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local mechs = workspace:FindFirstChild("Mechs")
	params.FilterDescendantsInstances = if mechs then { folder, mechs } else { folder }
	params.RespectCanCollide = true
	params.CollisionGroup = "Mechs"
	local hit = workspace:Raycast(marker.Position, Vector3.yAxis * -FLOOR_REACH, params)
	if not hit then
		return nil
	end
	local way = marker.CFrame.LookVector * Vector3.new(1, 0, 1)
	return if way.Magnitude > 0.01 then CFrame.lookAt(hit.Position, hit.Position + way) else CFrame.new(hit.Position)
end

function YardTargets.start(yard: Model)
	local ring = yard:FindFirstChild("HangarRing")
	local folder = ring and ring:FindFirstChild("YardTargets")
	if not folder then
		return
	end
	local markers = folder:GetChildren()
	table.sort(markers, function(one: Instance, other: Instance)
		return one.Name < other.Name
	end)
	local spots: { Spot } = {}
	for _, marker in markers do
		local ground = if marker:IsA("BasePart") then groundOf(marker, folder) else nil
		if not ground then
			warn(`{marker:GetFullName()} is no part with a floor below it, so it gets no target`)
			continue
		end
		local turn = #spots % #KINDS + 1
		table.insert(grounds, ground.Position)
		table.insert(spots, {
			name = `YardTarget{#spots + 1}`,
			ground = ground,
			build = BotBuilds.painted(KINDS[turn], BotBuilds.COATS[turn]),
			mech = nil,
			next = nil,
			backAt = 0,
		})
	end
	task.spawn(function()
		while true do
			for _, spot in spots do
				update(spot)
			end
			task.wait(TICK)
		end
	end)
end

return YardTargets
