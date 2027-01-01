--!strict
-- Guides a new player through their first fight: it plugs them in, puts a target in the nearest practice arena and
-- gives them a Rustbox once it is destroyed. Their device shows the step from the player's attributes.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Parts = require(ReplicatedStorage.Shared.Parts)
local StarterKit = require(ReplicatedStorage.Shared.StarterKit)
local Steps = require(ReplicatedStorage.Shared.FirstFight)
local BotBrain = require(script.Parent.BotBrain)
local BotBuilds = require(script.Parent.BotBuilds)
local Bots = require(script.Parent.Bots)
local ClearSpot = require(script.Parent.ClearSpot)
local Docks = require(script.Parent.Docks)
local MechAssembly = require(script.Parent.MechAssembly)
local MechHealth = require(script.Parent.MechHealth)
local Funnels = require(script.Parent.Funnels)
local PlayerData = require(script.Parent.PlayerData)
local Practice = require(script.Parent.Practice)
local PracticeRoute = require(script.Parent.PracticeRoute)
local PracticeTarget = require(script.Parent.PracticeTarget)

local FirstFight = {}

type Visit = {
	stage: Steps.Stage,
	target: Model?,
	-- The practice arena with the target in it. Nothing in the yard, which has no walls to lead around.
	zone: ClearSpot.Place?,
	-- The ground under the target.
	ground: Vector3?,
	isDestroyed: boolean,
	-- How many Rustboxes they had right after getting the free one.
	rustboxes: number,
	-- The body that was plugged in already.
	seated: Model?,
	-- Whether they left their mech. From then on they get in by themselves.
	isFree: boolean,
}

local TICK = 0.2
-- Oxide Red, Soot and Bone. The prompt calls the target the red mech, and the first color is the one of its blocks.
local RED = { 5, 3, 1 }
-- How far in front of the target a new player starts, in studs. From farther away it is a dot, and closer its legs hide
-- behind their own mech.
local START_AWAY = 320
-- How far above the target's middle their crosshair starts, in studs. From there even a shot that lands 15 studs lower hits
-- its body, and not the gap between its legs.
local AIM_ABOVE = 5
-- The target explodes with this share of its Power left, or less. Any other mech fights on until `Damage.EXPLODES_AT`. Whoever
-- only holds the trigger shoots its middle out, and the gun that is left drops out of their crosshair.
local WRECKED = 1 / 3

local visits: { [Player]: Visit } = {}

-- A copy of the starter mech that stands its ground and shoots back, badly.
local function addTarget(player: Player, visit: Visit, home: Vector3)
	local zone, arena = Practice.nearest(home)
	local spot = ClearSpot.find(zone, 0)
	local build = BotBuilds.painted(StarterKit.build, RED)
	-- It drops the last bit, because the ground there can be uneven.
	local ground = CFrame.lookAt(spot, Vector3.new(home.X, spot.Y, home.Z)) + Vector3.yAxis * 2
	local mech = MechAssembly.create(build, ground)
	mech.Name = `Target{player.UserId}`
	PracticeTarget.add(mech, build, arena, player.UserId, function()
		visit.isDestroyed = true
	end)
	Bots.add(mech, BotBrain.EASIEST, function()
		local own = Docks.piloted(player)
		return if own and own:GetAttribute("Practice") == arena then { own } else {}
	end, true)
	visit.target, visit.zone, visit.ground = mech, if arena ~= MechHealth.YARD then zone else nil, spot
end

-- In a hangar with a yard, puts the player's mech right in front of the target, where its weapons work. So the first thing
-- a new player sees is what to shoot. Returns false if something is in the way there, and the mech stays in its dock.
local function moveOut(player: Player, visit: Visit): boolean
	local mech, home, ground, target = Docks.piloted(player), Docks.homeOf(player), visit.ground, visit.target
	if not mech or not home or not ground or not target or visit.zone then
		return false
	end
	local way = Vector3.new(home.X - ground.X, 0, home.Z - ground.Z).Unit
	local facing = CFrame.lookAt(ground + way * START_AWAY, ground)
	local _, size = mech:GetBoundingBox()
	local wide = math.max(size.X, size.Z)
	local free = ClearSpot.free(facing, Vector3.new(wide, size.Y, wide))
	if not free then
		return false
	end
	mech:PivotTo(facing.Rotation + free + Vector3.yAxis * (mech:GetPivot().Position.Y - home.Y))
	mech:SetAttribute("LookAt", target:GetPivot().Position + Vector3.yAxis * AIM_ABOVE)
	Docks.handOver(player, mech)
	return true
end

-- Blows up a target that is as good as beaten, as the player's kill.
local function finish(target: Model, attacker: Model)
	local left = MechHealth.powerLeft(target)
	if left > 0 and left <= WRECKED then
		for index in StarterKit.build do
			MechHealth.hitPart(target, index, 1e6, attacker, "Shot")
		end
	end
end

-- A hangar with a yard has no airlocks: its places have no door, and players press FIGHT from anywhere.
local function hasYard(yard: Model): boolean
	local ring = yard:FindFirstChild("HangarRing")
	local folder = ring and ring:FindFirstChild("Airlocks")
	local first = folder and folder:GetChildren()[1]
	return first ~= nil and first:FindFirstChild("HangarDoor") == nil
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

-- Whether the mech still has what a valid mech needs: a way to move and a way to deal damage.
local function canFight(mech: Model): boolean
	local has: { [string]: boolean } = {}
	for _, block in mech:GetChildren() do
		local part = Parts.list[block.Name]
		if part and block:IsA("BasePart") and block:GetAttribute("Index") ~= nil then
			has[part.kind] = true
		end
	end
	return has.Movement == true and has.Weapon == true
end

local function rustboxes(player: Player): number
	local save = PlayerData.get(player)
	return if save then save.crates.Rustbox or 0 else 0
end

local function isMatchOn(): boolean
	local state = ReplicatedStorage:FindFirstChild("MatchState")
	return state ~= nil and Steps.isMatchOn(state:GetAttribute("Phase"))
end

-- Looks at what the player did since the last time. Returns false once there is nothing left to show.
local function step(yard: Model, player: Player, visit: Visit): boolean
	local mech = Docks.piloted(player)
	if mech and mech:GetAttribute("InMatch") == true then
		-- Whoever is in a real match needs no guide anymore. If they have no Rustbox yet, the match brings it.
		return false
	end
	-- The target can shoot off their only gun or both legs. Only a kill would bring them back, so the lesson does that
	-- at once.
	if mech and Steps.isFight(visit.stage) and not visit.isDestroyed and not canFight(mech) then
		MechHealth.repair(mech)
	end
	if mech and visit.target and not visit.isDestroyed then
		finish(visit.target, mech)
	end
	-- A crate from a match counts too, so opening any of them ends that step.
	visit.rustboxes = math.max(visit.rustboxes, rustboxes(player))
	local target = visit.target
	local stage = Steps.next(visit.stage, {
		inArena = mech ~= nil and target ~= nil and mech:GetAttribute("Practice") == target:GetAttribute("Practice"),
		wasHit = target ~= nil and MechHealth.hitSince(target, 0),
		isDestroyed = visit.isDestroyed,
		hasOpened = rustboxes(player) < visit.rustboxes,
		isReady = player:GetAttribute("Ready") == true,
	})
	if not stage then
		Funnels.firstFight(player, nil, mech ~= nil)
		return false
	end
	if stage == "Crate" and visit.stage ~= "Crate" then
		PlayerData.finishFirstFight(player, true)
		visit.rustboxes = rustboxes(player)
	end
	visit.stage = stage

	local character = player.Character
	if character and character == visit.seated and Docks.isDocked(player) then
		visit.isFree = true
	end
	player:SetAttribute("InFirstFight", if Steps.isFight(stage) and not visit.isFree then true else nil)
	if Steps.isFight(stage) and not visit.isFree and Docks.isDocked(player) and Docks.board(player) then
		visit.seated = character
		if moveOut(player, visit) then
			-- Their weapons turn on in a moment. Until then it would tell them to walk.
			return true
		end
	end
	mech = Docks.piloted(player)
	if mech and visit.zone and player:GetAttribute("Ready") == true then
		-- They walked past the first fight into an airlock. The way to the target would lead them out again.
		show(player, nil, nil)
		return true
	end
	local isDocked = Docks.isDocked(player)
	-- Pressing FIGHT works from anywhere, so there is nowhere to lead them.
	local isQueueStep = stage == "Airlock" and hasYard(yard)
	if Steps.isFight(stage) and not mech and not (isDocked and visit.isFree) then
		-- They are still loading, about to be plugged in, or their mech just exploded. There is nothing for them to do.
		show(player, nil, nil)
		return true
	end
	Funnels.firstFight(player, stage, mech ~= nil)
	player:SetAttribute("GuideOnFoot", isDocked)
	local at: Vector3? = nil
	if mech and stage == "Airlock" and not isQueueStep and not isMatchOn() then
		at = nearestAirlock(yard, player, mech:GetPivot().Position)
	elseif mech and target and Steps.isFight(stage) then
		local zone = visit.zone
		if zone and stage == "Walk" then
			at = PracticeRoute.next(mech:GetPivot().Position, zone.CFrame, yard:GetPivot().Position)
		end
		at = at or target:GetPivot().Position
	elseif isDocked and stage ~= "Crate" and not isQueueStep then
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
	-- From the start, so the buttons it hides never show for a moment.
	player:SetAttribute("InFirstFight", true)
	local home = Docks.homeOf(player)
	while not home and player.Parent do
		task.wait(TICK)
		home = Docks.homeOf(player)
	end
	if not home or not player.Parent then
		return
	end
	local visit: Visit = {
		stage = "Walk",
		target = nil,
		zone = nil,
		ground = nil,
		isDestroyed = false,
		rustboxes = 0,
		seated = nil,
		isFree = false,
	}
	visits[player] = visit
	addTarget(player, visit, home)
	while player.Parent and visits[player] == visit and step(yard, player, visit) do
		task.wait(TICK)
	end
	visits[player] = nil
	show(player, nil, nil)
	player:SetAttribute("InFirstFight", nil)
	if visit.target then
		visit.target:Destroy()
	end
end

-- Ends the first fight for good. Skipping it before the target is beaten moves the Rustbox to after their first match.
function FirstFight.skip(player: Player)
	local visit = visits[player]
	if visit then
		visits[player] = nil
		Funnels.skippedFirstFight(player, visit.stage)
		PlayerData.finishFirstFight(player, visit.isDestroyed)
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
