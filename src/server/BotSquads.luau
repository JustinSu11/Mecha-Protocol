--!strict
-- The squads of bots. During the break they come out of free docks and walk to free airlocks, like players do. Those
-- that the match has room for ride up with everyone else. In a hangar with a yard, the "airlocks" are the places in the
-- yard where bots wait, and players don't need them.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")
local MechSize = require(ReplicatedStorage.Shared.MechSize)
local Parts = require(ReplicatedStorage.Shared.Parts)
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
local Leaving = require(script.Parent.Leaving)
local MechAssembly = require(script.Parent.MechAssembly)
local MechHealth = require(script.Parent.MechHealth)
local Practice = require(script.Parent.Practice)

local BotSquads = {}

export type Bot = { squad: number, name: string }
-- `size` is how many bots share a squad, and `spacing` how far apart they stand. `claims` says which airlocks players
-- hold, `piloted` are the mechs they drive, and `homes` is where the docks of players are.
export type Hangar = {
	airlocks: { Model },
	claims: { [Model]: number },
	piloted: { Model },
	homes: { Vector3 },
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
-- `exit` is an airlock that the squad gave up but isn't out of yet. It keeps that one until then.
type Squad = { number: number, airlock: Model, exit: Model?, members: { Member } }

-- Squads of players count up from 1, so these never meet.
local FIRST_SQUAD = 1000
-- Seconds between two squads that show up, and how long a mech stands in its dock first. Starting values.
local COME_AFTER_MIN, COME_AFTER_MAX = 1, 4
local DOCKED_MIN, DOCKED_MAX = 2, 5
-- The room around the way into an airlock that has to be clear, in studs.
local LANE_MARGIN = 20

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
local function spotIn(airlock: Model, lane: number, hangar: Hangar): CFrame
	local platform = platformOf(airlock)
	local across = (lane - (hangar.size + 1) / 2) * hangar.spacing
	return platform.CFrame * CFrame.new(across, platform.Size.Y / 2, 0)
end

-- In front of the door of the airlock, where nothing is in the way to the next one.
local function outside(airlock: Model, lane: number, hangar: Hangar): Vector3
	local door = BotPlan.outside(platformOf(airlock).Size.Z)
	return (spotIn(airlock, lane, hangar) * CFrame.new(0, 0, door)).Position
end

-- Whether a mech still has to come out of the door.
local function isInside(airlock: Model, mech: Model): boolean
	local platform = platformOf(airlock)
	local at = platform.CFrame:PointToObjectSpace(mech:GetPivot().Position)
	return math.abs(at.X) < platform.Size.X / 2
		and at.Z > -platform.Size.Z / 2
		and at.Z < BotPlan.outside(platform.Size.Z) - 15
end

local function speedOf(mech: Model): number
	local speed = mech:GetAttribute("Speed")
	return if typeof(speed) == "number" then math.max(speed, 1) else 1
end

-- Whether a mech is still in the way of one that drives into this airlock.
local function isInLane(airlock: Model, mech: Model): boolean
	local platform = platformOf(airlock)
	local at = platform.CFrame:PointToObjectSpace(mech:GetPivot().Position)
	return math.abs(at.X) < platform.Size.X / 2 + LANE_MARGIN and at.Z < BotPlan.outside(platform.Size.Z) + LANE_MARGIN
end

-- The players' mechs that drive toward an airlock right now. Nobody drives to a place in the yard to get ready.
local function visitors(airlock: Model, hangar: Hangar): { Model }
	local platform = platformOf(airlock)
	local found: { Model } = {}
	if ArenaLaunch.isInYard(airlock) then
		return found
	end
	for _, mech in hangar.piloted do
		local root = mech.PrimaryPart
		if root then
			local at = platform.CFrame:PointToObjectSpace(root.Position)
			local speed = platform.CFrame:VectorToObjectSpace(root.AssemblyLinearVelocity)
			if BotPlan.isComing(at.X, at.Z, speed.X, speed.Z, platform.Size.X, platform.Size.Z) then
				table.insert(found, mech)
			end
		end
	end
	return found
end

-- Whether a player's mech stands where a bot would wait in the yard.
local function isOccupied(airlock: Model, hangar: Hangar): boolean
	if not ArenaLaunch.isInYard(airlock) then
		return false
	end
	local platform = platformOf(airlock)
	for _, mech in hangar.piloted do
		local at = platform.CFrame:PointToObjectSpace(mech:GetPivot().Position)
		local reach = platform.Size.X / 2 + MechSize.beyond(mech)
		if math.abs(at.X) < reach and math.abs(at.Z) < reach then
			return true
		end
	end
	return false
end

-- Whether a bot is where it goes up from: in its airlock, or anywhere in the yard.
local function isThere(airlock: Model, mech: Model): boolean
	if ArenaLaunch.isInYard(airlock) then
		return Practice.isInYard(mech:GetPivot().Position)
	end
	return ArenaLaunch.isAboard(airlock, mech)
end

-- Where a mech goes first on its way to its place in an airlock.
local function wayTo(airlock: Model, mech: Model, lane: number, hangar: Hangar): { Vector3 }
	-- Some docks stand beside their airlock, and a mech that comes in at a slant gets stuck on the door.
	local via = { outside(airlock, lane, hangar) }
	if ArenaLaunch.isInYard(airlock) and not isThere(airlock, mech) then
		-- Straight out of the gate of its own dock before it turns, or it gets stuck in there.
		local own, least = airlock, math.huge
		for _, other in hangar.airlocks do
			local distance = (platformOf(other).Position - mech:GetPivot().Position).Magnitude
			if distance < least then
				own, least = other, distance
			end
		end
		if own ~= airlock then
			table.insert(via, 1, outside(own, lane, hangar))
		end
	end
	return via
end

-- Whether a mech in an airlock would run into one of its visitors in the door.
local function isTrapped(airlock: Model, mech: Model, coming: { Model }): boolean
	local platform, root = platformOf(airlock), mech.PrimaryPart
	local frame, size = platform.CFrame, platform.Size
	local at = frame:PointToObjectSpace(mech:GetPivot().Position)
	local isParked = root ~= nil and root.Anchored
	for _, visitor in coming do
		local from = frame:PointToObjectSpace(visitor:GetPivot().Position).Z
		local visitorRoot = visitor.PrimaryPart
		local speedZ = if visitorRoot then frame:VectorToObjectSpace(visitorRoot.AssemblyLinearVelocity).Z else nil
		local closing = BotPlan.closing(speedOf(visitor), speedZ)
		local past = MechSize.beyond(visitor)
		if not BotPlan.canLeave(at.X, at.Z, speedOf(mech), isParked, from, closing, size.X, size.Z, past) then
			return true
		end
	end
	return false
end

-- The airlocks closest to the docks of players. That is where they go first.
local function atHome(hangar: Hangar): { [Model]: boolean }
	local found: { [Model]: boolean } = {}
	for _, home in hangar.homes do
		local closest: Model? = nil
		local least = math.huge
		for _, airlock in hangar.airlocks do
			local distance = (platformOf(airlock).Position - home).Magnitude
			if distance < least then
				closest, least = airlock, distance
			end
		end
		if closest then
			found[closest] = true
		end
	end
	return found
end

-- The nearest free airlock. One in front of a player's dock only if there is no other.
local function nearestAirlock(from: Vector3, hangar: Hangar): Model?
	local homes = atHome(hangar)
	local held: { [Model]: boolean } = {}
	for _, squad in squads do
		held[squad.airlock] = true
		if squad.exit then
			held[squad.exit] = true
		end
	end
	local best: Model? = nil
	local least, bestAtHome = math.huge, true
	for _, airlock in hangar.airlocks do
		if held[airlock] or hangar.claims[airlock] then
			continue
		end
		local distance, isAtHome = (platformOf(airlock).Position - from).Magnitude, homes[airlock] == true
		local isBetter = if isAtHome == bestAtHome then distance < least else bestAtHome
		if isBetter and #visitors(airlock, hangar) == 0 and not isOccupied(airlock, hangar) then
			best, least, bestAtHome = airlock, distance, isAtHome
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
		Leaving.remove(member.mech)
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
	local squad: Squad = { number = lastNumber, airlock = airlock, exit = nil, members = {} }
	for lane = 1, hangar.size do
		local build = BotBuilds.varied(BotBuilds.list[random:NextInteger(1, #BotBuilds.list)], Parts.designs, function()
			return random:NextNumber()
		end)
		local coat = BotBuilds.COATS[random:NextInteger(1, #BotBuilds.COATS)]
		local painted = BotBuilds.painted(build, coat)
		local loan = loans[lane]
		local walks = loan ~= nil and now ~= nil
		local ground = if loan and now then loan.ground else spotIn(airlock, lane, hangar)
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

-- Whether a squad can't get out of an airlock anymore, because a player is in the door or will be there first.
local function isShutIn(squad: Squad, airlock: Model, hangar: Hangar): boolean
	local coming = visitors(airlock, hangar)
	for _, member in squad.members do
		local mech = member.mech
		if member.leaveAt then
			continue
		elseif hangar.claims[airlock] and isInside(airlock, mech) then
			return true
		elseif isInLane(airlock, mech) and isTrapped(airlock, mech, coming) then
			return true
		end
	end
	return false
end

local function hasLeft(squad: Squad, airlock: Model): boolean
	for _, member in squad.members do
		if isInLane(airlock, member.mech) then
			return false
		end
	end
	return true
end

-- In the yard, a squad on its way goes to another place once a player's mech stands on theirs. One that waits there already stays.
local function makeWay(squad: Squad, hangar: Hangar)
	if not isOccupied(squad.airlock, hangar) then
		return
	end
	for _, member in squad.members do
		local root = member.mech.PrimaryPart
		if not member.leaveAt and root and root.Anchored then
			return
		end
	end
	local other = nearestAirlock(platformOf(squad.airlock).Position, hangar)
	if not other then
		return
	end
	squad.airlock = other
	for lane, member in squad.members do
		if not member.leaveAt then
			local mech = member.mech
			BotWalk.start(mech, spotIn(other, lane, hangar) * member.lift, wayTo(other, mech, lane, hangar))
		end
	end
end

-- Sends a squad to another airlock when a player comes for theirs, while there is still room to get out. If the two
-- would meet in the door, the squad leaves the game before that, and another one comes out of the docks.
local function makeRoom(hangar: Hangar)
	for _, squad in table.clone(squads) do
		local exit, old = squad.exit, squad.airlock
		if ArenaLaunch.isInYard(old) then
			makeWay(squad, hangar)
			continue
		end
		if exit and hasLeft(squad, exit) then
			squad.exit, exit = nil, nil
		end
		if (exit and isShutIn(squad, exit, hangar)) or isShutIn(squad, old, hangar) then
			disband(squad)
			continue
		elseif not hangar.claims[old] and #visitors(old, hangar) == 0 then
			continue
		end
		local exits: { [number]: Vector3 } = {}
		for lane, member in squad.members do
			if not member.leaveAt then
				if exit and isInside(exit, member.mech) then
					exits[lane] = outside(exit, lane, hangar)
				elseif isInside(old, member.mech) then
					exits[lane] = outside(old, lane, hangar)
				end
			end
		end
		local other = nearestAirlock(platformOf(old).Position, hangar)
		if not other then
			-- Nowhere to go. With time left, the player may still turn away.
			if hangar.claims[old] then
				disband(squad)
			end
			continue
		end
		squad.airlock = other
		squad.exit = exit or old
		for lane, member in squad.members do
			if not member.leaveAt then
				local via = { outside(other, lane, hangar) }
				if exits[lane] then
					table.insert(via, 1, exits[lane])
				end
				BotWalk.start(member.mech, spotIn(other, lane, hangar) * member.lift, via)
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
				local goal = spotIn(squad.airlock, lane, hangar) * member.lift
				BotWalk.start(member.mech, goal, wayTo(squad.airlock, member.mech, lane, hangar))
			end
		end
	end
end

-- How many squads of bots have a mech in their airlock, or out in the yard.
function BotSquads.arrived(): number
	local count = 0
	for _, squad in squads do
		for _, member in squad.members do
			if isThere(squad.airlock, member.mech) then
				count += 1
				break
			end
		end
	end
	return count
end

-- The doors are shutting. Returns `count` squads that stand ready in their airlocks, and the others leave.
-- Bots that are still on their way are put in their airlock. In the yard, only those that aren't out there yet.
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
			if not isThere(squad.airlock, mech) then
				mech:PivotTo(spotIn(squad.airlock, lane, hangar) * member.lift)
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

-- Lets the bots go once the lifts are up. `targets` returns the mechs that a squad may fight. With `isEasy`, none of them
-- aims well.
function BotSquads.start(targets: (squad: number) -> { Model }, isEasy: boolean)
	for mech, bot in fighting do
		local root = mech.PrimaryPart
		if mech.Parent and root then
			root.Anchored = false
			local roll = random:NextNumber()
			Bots.add(mech, if isEasy then BotBrain.easySkill(roll) else BotBrain.skill(roll), function()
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
