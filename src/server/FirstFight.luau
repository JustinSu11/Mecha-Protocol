--!strict
-- Guides a new player through their first fight: it plugs them in, puts a target in the nearest practice arena, lends
-- them Scrap for one repair and gives them a Rustbox. Their device shows the step from the player's attributes.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterKit = require(ReplicatedStorage.Shared.StarterKit)
local Steps = require(ReplicatedStorage.Shared.FirstFight)
local BotBrain = require(script.Parent.BotBrain)
local BotBuilds = require(script.Parent.BotBuilds)
local Bots = require(script.Parent.Bots)
local Collisions = require(script.Parent.Collisions)
local Docks = require(script.Parent.Docks)
local MechAssembly = require(script.Parent.MechAssembly)
local MechHealth = require(script.Parent.MechHealth)
local Funnels = require(script.Parent.Funnels)
local PlayerData = require(script.Parent.PlayerData)
local Practice = require(script.Parent.Practice)
local PracticeRoute = require(script.Parent.PracticeRoute)
local Scavenging = require(script.Parent.Scavenging)

local FirstFight = {}

type Visit = {
	stage: Steps.Stage,
	target: Model?,
	-- The practice arena with the target in it.
	zone: BasePart?,
	isDestroyed: boolean,
	-- How many Rustboxes they had right after getting the free one.
	rustboxes: number,
	-- The body that was plugged in already.
	seated: Model?,
	-- Whether they left their mech or fought a real match. From then on they get in by themselves.
	isFree: boolean,
}

local TICK = 0.2
-- More than a full repair of a starter mech costs. What is left over is taken back.
local REPAIR_SCRAP = 5000
-- Where a target may stand, as shares of the practice arena's size from its middle, and the room it needs.
local SHARES = { 0, 0.25, -0.25 }
local ROOM = Vector3.new(80, 90, 80)
-- How far above the ground that room starts, and how uneven the ground may be.
local CLEARANCE, UNEVEN = 5, 5

local visits: { [Player]: Visit } = {}

-- The first spot on the floor with nothing in the way, such as scrap or another player's target.
local function findSpot(zone: BasePart): Vector3
	local mechs = workspace:FindFirstChild("Mechs")
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = if mechs then { mechs } else {}
	params.RespectCanCollide = true
	params.CollisionGroup = "Mechs"
	local spots: { Vector3 } = {}
	local lowest = math.huge
	for _, x in SHARES do
		for _, z in SHARES do
			local from = (zone.CFrame * CFrame.new(x * zone.Size.X, 0, z * zone.Size.Z)).Position
			local hit = workspace:Raycast(from, Vector3.yAxis * -zone.Size.Y, params)
			if hit then
				table.insert(spots, hit.Position)
				lowest = math.min(lowest, hit.Position.Y)
			end
		end
	end
	local overlap = OverlapParams.new()
	overlap.RespectCanCollide = true
	for _, spot in spots do
		local middle = zone.CFrame.Rotation + spot + Vector3.yAxis * (CLEARANCE + ROOM.Y / 2)
		if spot.Y < lowest + UNEVEN and #workspace:GetPartBoundsInBox(middle, ROOM, overlap) == 0 then
			return spot
		end
	end
	return spots[1] or zone.Position - Vector3.yAxis * (zone.Size.Y / 2)
end

-- A copy of the starter mech that stands its ground and shoots back, badly.
local function addTarget(player: Player, visit: Visit, home: Vector3)
	local zone, arena = Practice.nearest(home)
	local spot = findSpot(zone)
	local build = BotBuilds.painted(StarterKit.build, BotBuilds.COATS[1])
	local mech = MechAssembly.create(build, CFrame.lookAt(spot, Vector3.new(home.X, spot.Y, home.Z)))
	mech.Name = `Target{player.UserId}`
	mech:SetAttribute("Practice", arena)
	mech:SetAttribute("Armed", true)
	MechHealth.add(mech, build, function()
		visit.isDestroyed = true
	end)
	Collisions.add(mech)
	mech.Parent = workspace:FindFirstChild("Mechs")
	Bots.add(mech, BotBrain.EASIEST, function()
		local own = Docks.piloted(player)
		return if own and own:GetAttribute("Practice") == arena then { own } else {}
	end, true)
	visit.target, visit.zone = mech, zone
end

-- The nearest airlock without another player's mech in it.
local function nearestAirlock(yard: Model, player: Player, from: Vector3): Vector3?
	local ring = yard:FindFirstChild("HangarRing")
	local folder = ring and ring:FindFirstChild("Airlocks")
	local others: { Vector3 } = {}
	for _, other in Players:GetPlayers() do
		local mech = if other ~= player then Docks.piloted(other) else nil
		if mech then
			table.insert(others, mech:GetPivot().Position)
		end
	end
	local best: Vector3? = nil
	local least = math.huge
	for _, airlock in if folder then folder:GetChildren() else {} do
		local platform = airlock:FindFirstChild("Platform")
		if not platform or not platform:IsA("BasePart") then
			continue
		end
		local isTaken = false
		for _, at in others do
			isTaken = isTaken or (at - platform.Position).Magnitude < platform.Size.X
		end
		local distance = (platform.Position - from).Magnitude
		if not isTaken and distance < least then
			best, least = platform.Position, distance
		end
	end
	return best
end

local function show(player: Player, stage: Steps.Stage?, at: Vector3?)
	player:SetAttribute("Guide", stage)
	player:SetAttribute("GuideAt", at)
end

local function rustboxes(player: Player): number
	local save = PlayerData.get(player)
	return if save then save.crates.Rustbox or 0 else 0
end

-- Looks at what the player did since the last time. Returns false once there is nothing left to show.
local function step(yard: Model, player: Player, visit: Visit): boolean
	local mech = Docks.piloted(player)
	if mech and mech:GetAttribute("InMatch") == true then
		-- The first fight goes on after the match, but it doesn't put them in their mech anymore.
		visit.isFree = true
		show(player, nil, nil)
		return visit.stage ~= "Airlock"
	end
	-- A crate from a match counts too, so opening any of them ends that step.
	visit.rustboxes = math.max(visit.rustboxes, rustboxes(player))
	local target = visit.target
	local stage = Steps.next(visit.stage, {
		inArena = mech ~= nil and target ~= nil and mech:GetAttribute("Practice") == target:GetAttribute("Practice"),
		wasHit = target ~= nil and MechHealth.hitSince(target, 0),
		isDestroyed = visit.isDestroyed,
		-- Leaving the practice arena or the mech repairs everything.
		isWhole = mech == nil or MechHealth.condition(mech) > 0.999,
		hasOpened = rustboxes(player) < visit.rustboxes,
		isReady = player:GetAttribute("Ready") == true,
	})
	if not stage then
		Funnels.firstFight(player, nil, mech ~= nil)
		return false
	end
	if stage == "Crate" and visit.stage ~= "Crate" then
		if mech then
			Scavenging.takeBack(mech)
		end
		PlayerData.finishFirstFight(player, true)
		visit.rustboxes = rustboxes(player)
	end
	visit.stage = stage

	local character = player.Character
	if character and character == visit.seated and Docks.isDocked(player) then
		visit.isFree = true
	end
	if Steps.isFight(stage) and not visit.isFree and Docks.isDocked(player) and Docks.board(player) then
		visit.seated = character
	end
	mech = Docks.piloted(player)
	if mech and player:GetAttribute("Ready") == true then
		-- They walked past the first fight into an airlock. The way to the target would lead them out again.
		show(player, nil, nil)
		return true
	end
	local isDocked = Docks.isDocked(player)
	if Steps.isFight(stage) and not mech and not (isDocked and visit.isFree) then
		-- They are still loading, about to be plugged in, or their mech just exploded. There is nothing for them to do.
		show(player, nil, nil)
		return true
	end
	Funnels.firstFight(player, stage, mech ~= nil)
	player:SetAttribute("GuideOnFoot", isDocked)
	local at: Vector3? = nil
	if mech and stage == "Repair" then
		Scavenging.lend(mech, REPAIR_SCRAP)
	elseif mech and stage == "Airlock" then
		at = nearestAirlock(yard, player, mech:GetPivot().Position)
	elseif mech and target and Steps.isFight(stage) then
		local zone = visit.zone
		if zone and stage == "Walk" then
			at = PracticeRoute.next(mech:GetPivot().Position, zone.CFrame, yard:GetPivot().Position)
		end
		at = at or target:GetPivot().Position
	elseif isDocked and stage ~= "Crate" then
		-- The way back to their mech.
		at = Docks.rigPosition(player)
	end
	show(player, stage, at)
	return true
end

local function run(yard: Model, player: Player)
	local save = PlayerData.wait(player)
	if not save or save.firstFightDone then
		return
	end
	local home = Docks.homeOf(player)
	while not home and player.Parent do
		task.wait(TICK)
		home = Docks.homeOf(player)
	end
	if not home or not player.Parent then
		return
	end
	local visit: Visit =
		{ stage = "Walk", target = nil, zone = nil, isDestroyed = false, rustboxes = 0, seated = nil, isFree = false }
	visits[player] = visit
	addTarget(player, visit, home)
	while player.Parent and visits[player] == visit and step(yard, player, visit) do
		task.wait(TICK)
	end
	visits[player] = nil
	show(player, nil, nil)
	local mech = Docks.piloted(player)
	if mech then
		Scavenging.takeBack(mech)
	end
	if visit.target then
		visit.target:Destroy()
	end
end

-- Ends the first fight for good. Skipping it before the target is beaten gives no Rustbox.
function FirstFight.skip(player: Player)
	local visit = visits[player]
	if visit then
		visits[player] = nil
		Funnels.skippedFirstFight(player, visit.stage)
		PlayerData.finishFirstFight(player, false)
	end
end

function FirstFight.start(yard: Model)
	Players.PlayerAdded:Connect(function(player)
		run(yard, player)
	end)
	for _, player in Players:GetPlayers() do
		task.spawn(run, yard, player)
	end
end

return FirstFight
