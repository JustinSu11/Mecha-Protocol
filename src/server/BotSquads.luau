--!strict
-- The squads of bots. During the break they come out of free docks and walk to free airlocks, like players do. Those
-- that the match has room for ride up with everyone else.
local Workspace = game:GetService("Workspace")
local ArenaLaunch = require(script.Parent.ArenaLaunch)
local BotBrain = require(script.Parent.BotBrain)
local BotBuilds = require(script.Parent.BotBuilds)
local BotPilots = require(script.Parent.BotPilots)
local BotPlan = require(script.Parent.BotPlan)
local BotWalk = require(script.Parent.BotWalk)
local Bots = require(script.Parent.Bots)
local Collisions = require(script.Parent.Collisions)
local Docks = require(script.Parent.Docks)
local Fights = require(script.Parent.Fights)
local MechAssembly = require(script.Parent.MechAssembly)
local MechHealth = require(script.Parent.MechHealth)

local BotSquads = {}

export type Bot = { squad: number, name: string }
-- `size` is how many bots share a squad, and `spacing` how far apart they stand. `claims` says which airlocks players
-- hold, and `piloted` are the mechs they drive.
export type Hangar = {
	airlocks: { Model },
	claims: { [Model]: number },
	piloted: { Model },
	size: number,
	spacing: number,
}
type Member = {
	mech: Model,
	name: string,
	-- From the floor to the mech's middle.
	lift: CFrame,
	-- When it leaves its dock, or nothing once it has.
	leaveAt: number?,
}
type Squad = { number: number, airlock: Model, members: { Member } }

-- Squads of players count up from 1, so these never meet.
local FIRST_SQUAD = 1000
-- Seconds between two squads that show up, and how long a mech stands in its dock first. Starting values.
local COME_AFTER_MIN, COME_AFTER_MAX = 1, 4
local DOCKED_MIN, DOCKED_MAX = 2, 5

local random = Random.new()
-- The squads in the hangar, before a match.
local squads: { Squad } = {}
local lastNumber = FIRST_SQUAD
local nextAt = 0
-- Every bot of the current match, also the destroyed ones.
local fighting: { [Model]: Bot } = {}

function BotSquads.list(): { [Model]: Bot }
	return fighting
end

local function platformOf(airlock: Model): BasePart
	local platform = airlock:FindFirstChild("Platform")
	assert(platform and platform:IsA("BasePart"), `Missing Platform in {airlock.Name}`)
	return platform
end

-- Where a squadmate stands in an airlock.
local function spotIn(squad: Squad, lane: number, hangar: Hangar): CFrame
	local platform = platformOf(squad.airlock)
	local across = (lane - (hangar.size + 1) / 2) * hangar.spacing
	return platform.CFrame * CFrame.new(across, platform.Size.Y / 2, 0)
end

-- In front of the door of the airlock, where nothing is in the way to the next one.
local function outside(squad: Squad, lane: number, hangar: Hangar): Vector3
	return (spotIn(squad, lane, hangar) * CFrame.new(0, 0, BotPlan.DOOR)).Position
end

-- Whether a mech still has to come out of the door.
local function isInside(airlock: Model, mech: Model): boolean
	local platform = platformOf(airlock)
	local at = platform.CFrame:PointToObjectSpace(mech:GetPivot().Position)
	return math.abs(at.X) < platform.Size.X / 2 and at.Z > -platform.Size.Z / 2 and at.Z < BotPlan.DOOR - 15
end

-- Whether a player drives toward an airlock right now.
local function isWanted(airlock: Model, hangar: Hangar): boolean
	local platform = platformOf(airlock)
	for _, mech in hangar.piloted do
		local root = mech.PrimaryPart
		if root then
			local at = platform.CFrame:PointToObjectSpace(root.Position)
			local speed = platform.CFrame:VectorToObjectSpace(root.AssemblyLinearVelocity)
			if BotPlan.isComing(at.X, at.Z, speed.X, speed.Z, platform.Size.X) then
				return true
			end
		end
	end
	return false
end

local function nearestAirlock(from: Vector3, hangar: Hangar): Model?
	local held: { [Model]: boolean } = {}
	for _, squad in squads do
		held[squad.airlock] = true
	end
	local best: Model? = nil
	local least = math.huge
	for _, airlock in hangar.airlocks do
		local distance = (platformOf(airlock).Position - from).Magnitude
		local isFree = not held[airlock] and not hangar.claims[airlock]
		if isFree and distance < least and not isWanted(airlock, hangar) then
			best, least = airlock, distance
		end
	end
	return best
end

-- The squad leaves the game, like players who quit.
local function disband(squad: Squad)
	local index = table.find(squads, squad)
	if index then
		table.remove(squads, index)
	end
	for _, member in squad.members do
		BotWalk.stop(member.mech)
		member.mech:Destroy()
		BotPilots.remove(member.mech)
	end
end

-- A player needs the dock of this mech's pilot.
local function giveUpDock(mech: Model)
	for _, squad in squads do
		for _, member in squad.members do
			if member.mech == mech then
				disband(squad)
				return
			end
		end
	end
	BotPilots.remove(mech)
end

-- Adds one squad. It starts in free docks, or right in its airlock if there are none or `now` is nothing.
local function add(hangar: Hangar, now: number?)
	local folder = Workspace:FindFirstChild("Mechs")
	assert(folder, "Missing the Mechs folder")
	local taken: { [string]: boolean } = {}
	for _, squad in squads do
		for _, member in squad.members do
			taken[member.name] = true
		end
	end
	local loans: { Docks.Loan } = {}
	local mechs: { [number]: Model } = {}
	for lane = 1, hangar.size do
		local loan = Docks.lend(function()
			giveUpDock(mechs[lane])
		end)
		if loan then
			loans[lane] = loan
		end
	end
	local from = if loans[1] then loans[1].ground.Position else Vector3.zero
	local airlock = nearestAirlock(from, hangar)
	if not airlock then
		for _, loan in loans do
			Docks.takeBack(loan)
		end
		return
	end
	lastNumber += 1
	local squad: Squad = { number = lastNumber, airlock = airlock, members = {} }
	for lane = 1, hangar.size do
		local build = BotBuilds.list[random:NextInteger(1, #BotBuilds.list)]
		local coat = BotBuilds.COATS[random:NextInteger(1, #BotBuilds.COATS)]
		local painted = BotBuilds.painted(build, coat)
		local loan = loans[lane]
		local walks = loan ~= nil and now ~= nil
		local ground = if loan and now then loan.ground else spotIn(squad, lane, hangar)
		local mech = MechAssembly.create(painted, ground)
		local root = mech.PrimaryPart
		assert(root, "The mech has no root")
		root.Anchored = true
		local name = BotPlan.name(taken, random:NextNumber())
		taken[name] = true
		mech.Name = name
		mech:SetAttribute("Pilot", name)
		mech:SetAttribute("Squad", squad.number)
		MechHealth.add(mech, painted, function()
			BotPilots.die(mech)
		end)
		Collisions.add(mech)
		Fights.unrank(mech)
		mech.Parent = folder
		mechs[lane] = mech
		squad.members[lane] = {
			mech = mech,
			name = name,
			lift = ground:ToObjectSpace(mech:GetPivot()),
			leaveAt = if walks and now then now + random:NextNumber(DOCKED_MIN, DOCKED_MAX) else nil,
		}
		if loan then
			task.spawn(BotPilots.seat, mech, name, loan)
		end
	end
	table.insert(squads, squad)
end

-- Sends a squad to another airlock when a player comes for theirs, while there is still room to get out. If a player
-- already stands in the door or no other airlock is free, the squad leaves, and another one comes out of the docks.
local function makeRoom(hangar: Hangar)
	for _, squad in table.clone(squads) do
		local old = squad.airlock
		local isClaimed = hangar.claims[old] ~= nil
		if not isClaimed and not isWanted(old, hangar) then
			continue
		end
		local exits: { [number]: Vector3 } = {}
		for lane, member in squad.members do
			if not member.leaveAt and isInside(old, member.mech) then
				exits[lane] = outside(squad, lane, hangar)
			end
		end
		local other = nearestAirlock(platformOf(old).Position, hangar)
		if isClaimed and (not other or next(exits) ~= nil) then
			disband(squad)
			continue
		elseif not other then
			continue
		end
		squad.airlock = other
		for lane, member in squad.members do
			if not member.leaveAt then
				local via = { outside(squad, lane, hangar) }
				if exits[lane] then
					table.insert(via, 1, exits[lane])
				end
				BotWalk.start(member.mech, spotIn(squad, lane, hangar) * member.lift, via)
			end
		end
	end
end

-- Keeps about `wanted` squads of bots around. Call it every moment of the break.
function BotSquads.gather(wanted: number, hangar: Hangar, now: number)
	while #squads > wanted do
		disband(squads[#squads])
	end
	makeRoom(hangar)
	for _, squad in table.clone(squads) do
		for _, member in squad.members do
			if BotWalk.isLost(member.mech) then
				disband(squad)
				break
			end
		end
	end
	if #squads < wanted and now >= nextAt then
		nextAt = now + random:NextNumber(COME_AFTER_MIN, COME_AFTER_MAX)
		add(hangar, now)
	end
	for _, squad in squads do
		for lane, member in squad.members do
			if member.leaveAt and now >= member.leaveAt then
				member.leaveAt = nil
				BotWalk.start(member.mech, spotIn(squad, lane, hangar) * member.lift)
			end
		end
	end
end

-- How many squads of bots have a mech in their airlock.
function BotSquads.arrived(): number
	local count = 0
	for _, squad in squads do
		for _, member in squad.members do
			if ArenaLaunch.isAboard(squad.airlock, member.mech) then
				count += 1
				break
			end
		end
	end
	return count
end

-- The doors are shutting. Returns `count` squads that stand ready in their airlocks, and the others leave.
-- Bots that are still on their way are put in their airlock.
function BotSquads.board(count: number, hangar: Hangar): { { airlock: Model, mechs: { Model } } }
	while #squads > count do
		disband(squads[#squads])
	end
	makeRoom(hangar)
	for _ = #squads + 1, count do
		add(hangar)
	end
	local ready: { { airlock: Model, mechs: { Model } } } = {}
	for _, squad in squads do
		local mechs: { Model } = {}
		for lane, member in squad.members do
			local mech = member.mech
			BotWalk.stop(mech)
			if not ArenaLaunch.isAboard(squad.airlock, mech) then
				mech:PivotTo(spotIn(squad, lane, hangar) * member.lift)
			end
			mech:SetAttribute("InMatch", true)
			fighting[mech] = { squad = squad.number, name = member.name }
			table.insert(mechs, mech)
		end
		table.insert(ready, { airlock = squad.airlock, mechs = mechs })
	end
	table.clear(squads)
	return ready
end

-- Lets the bots go once the lifts are up. `targets` returns the mechs that a squad may fight.
function BotSquads.start(targets: (squad: number) -> { Model })
	for mech, bot in fighting do
		local root = mech.PrimaryPart
		if mech.Parent and root then
			root.Anchored = false
			Bots.add(mech, BotBrain.skill(random:NextNumber()), function()
				return targets(bot.squad)
			end)
		end
	end
end

-- Takes the bots of the match out of the world.
function BotSquads.remove()
	for mech in fighting do
		mech:Destroy()
		BotPilots.remove(mech)
	end
end

-- Forgets the last match.
function BotSquads.clear()
	BotSquads.remove()
	table.clear(fighting)
end

return BotSquads
