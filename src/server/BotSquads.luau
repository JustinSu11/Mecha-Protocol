--!strict
-- The squads of bots. During the break they come out of free docks and walk to free airlocks, like players do. Those
-- that the match has room for ride up with everyone else.
-- Justin wants no bots in the hangar's yard (2026-12-24). In a hangar with one, nobody sees them there at all: they get built
-- out of sight during the break, and come up in the arena.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")
local MechSize = require(ReplicatedStorage.Shared.MechSize)
local Parts = require(ReplicatedStorage.Shared.Parts)
local ReadyBuilds = require(ReplicatedStorage.Shared.ReadyBuilds)
local ArenaLaunch = require(script.Parent.ArenaLaunch)
local BotBrain = require(script.Parent.BotBrain)
local BotBuilds = require(script.Parent.BotBuilds)
local BotPilots = require(script.Parent.BotPilots)
local BotPlan = require(script.Parent.BotPlan)
local BotWalk = require(script.Parent.BotWalk)
local Bots = require(script.Parent.Bots)
local Collisions = require(script.Parent.Collisions)
local Docks = require(script.Parent.Docks)
local Dome = require(script.Parent.Dome)
local Fights = require(script.Parent.Fights)
local Leaving = require(script.Parent.Leaving)
local MechAssembly = require(script.Parent.MechAssembly)
local MechHealth = require(script.Parent.MechHealth)

local BotSquads = {}

export type Bot = { squad: number, name: string }
-- `size` is how many bots share a squad, and `spacing` how far apart they stand. `claims` says which airlocks players
-- hold, `piloted` are the mechs they drive, and `homes` is where the docks of players are. With `isEasy`, one of the players
-- is still new.
export type Hangar = {
	airlocks: { Model },
	claims: { [Model]: number },
	piloted: { Model },
	homes: { Vector3 },
	size: number,
	spacing: number,
	isEasy: boolean,
}
type Member = {
	mech: Model,
	name: string,
	-- From the floor to the mech's middle.
	lift: CFrame,
	-- When it leaves its dock, or nothing once it has.
	leaveAt: number?,
}
-- `exit` is an airlock that the squad gave up but isn't out of yet. It keeps that one until then. `isStrong` is whether
-- one of them drives a mech that is too strong for the easy matches.
type Squad = { number: number, airlock: Model, exit: Model?, members: { Member }, isStrong: boolean }

-- Squads of players count up from 1, so these never meet.
local FIRST_SQUAD = 1000
-- Seconds between two squads that show up, and how long a mech stands in its dock first. Starting values.
local COME_AFTER_MIN, COME_AFTER_MAX = 1, 4
local DOCKED_MIN, DOCKED_MAX = 2, 5
-- The room around the way into an airlock that has to be clear, in studs.
local LANE_MARGIN = 20
-- How far under the yard's floor bots wait until the launch takes them to their lift, in studs.
local UNDER = 300

-- After the easy matches bots also drive stronger melee mechs, one of them the Gorilla that players can copy.
local builds = table.clone(BotBuilds.list)
table.move(BotBuilds.strong, 1, #BotBuilds.strong, #builds + 1, builds)
local gorilla = ReadyBuilds.find("ready-gorilla")
assert(gorilla, "Missing Gorilla")
table.insert(builds, gorilla.build)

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

-- Whether the hangar has a yard, so its bots stay out of sight.
local function isHiding(hangar: Hangar): boolean
	return ArenaLaunch.isInYard(hangar.airlocks[1])
end

-- Where a squadmate stands in an airlock.
local function spotIn(airlock: Model, lane: number, hangar: Hangar): CFrame
	local platform = platformOf(airlock)
	local across = (lane - (hangar.size + 1) / 2) * hangar.spacing
	return platform.CFrame * CFrame.new(across, platform.Size.Y / 2 - (if isHiding(hangar) then UNDER else 0), 0)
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

-- The players' mechs that drive toward an airlock right now.
local function visitors(airlock: Model, hangar: Hangar): { Model }
	local platform = platformOf(airlock)
	local found: { Model } = {}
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
		if
			not BotPlan.canLeave(
				at.X,
				at.Z,
				speedOf(mech) * BotWalk.SHARE,
				isParked,
				from,
				closing,
				size.X,
				size.Z,
				past
			)
		then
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
		if isBetter and #visitors(airlock, hangar) == 0 then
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
		local mech = member.mech
		BotWalk.stop(mech)
		if mech.Parent then
			Leaving.remove(mech)
		else
			-- Nobody has seen it yet, so there is nothing to fade.
			mech:Destroy()
		end
		BotPilots.remove(mech)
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

-- Adds one squad. It starts in free docks, or right in its airlock if there are none or `now` is nothing. In a hangar with a
-- yard its mechs aren't in the world yet.
local function add(hangar: Hangar, now: number?)
	local folder = Workspace:FindFirstChild("Mechs")
	assert(folder, "Missing the Mechs folder")
	local taken: { [string]: boolean } = {}
	for _, squad in squads do
		for _, member in squad.members do
			taken[member.name] = true
		end
	end
	local hides = isHiding(hangar)
	local loans: { Docks.Loan } = {}
	local mechs: { [number]: Model } = {}
	for lane = 1, if hides then 0 else hangar.size do
		local loan = Docks.lend(function()
			giveUpDock(mechs[lane])
		end)
		if loan then
			loans[lane] = loan
		end
	end
	local from = if loans[1] then loans[1].ground.Position else Vector3.zero
	local airlock = if hides then hangar.airlocks[1] else nearestAirlock(from, hangar)
	if not airlock then
		for _, loan in loans do
			Docks.takeBack(loan)
		end
		return
	end
	lastNumber += 1
	local squad: Squad = { number = lastNumber, airlock = airlock, exit = nil, members = {}, isStrong = false }
	for lane = 1, hangar.size do
		local pick = random:NextInteger(1, if hangar.isEasy then #BotBuilds.list else #builds)
		squad.isStrong = squad.isStrong or pick > #BotBuilds.list
		local build = BotBuilds.varied(builds[pick], Parts.designs, function()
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
		mech.Parent = if hides then nil else folder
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

-- Sends a squad to another airlock when a player comes for theirs, while there is still room to get out. If the two
-- would meet in the door, the squad leaves the game before that, and another one comes out of the docks.
local function makeRoom(hangar: Hangar)
	if isHiding(hangar) then
		return
	end
	for _, squad in table.clone(squads) do
		local exit, old = squad.exit, squad.airlock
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

-- Keeps about `wanted` squads of bots around. Call it every moment of the break. `every` is how many seconds go by
-- between two new squads, for a server that builds them behind the loading screen.
function BotSquads.gather(wanted: number, hangar: Hangar, now: number, every: number?)
	while #squads > wanted do
		disband(squads[#squads])
	end
	makeRoom(hangar)
	for _, squad in table.clone(squads) do
		if squad.isStrong and hangar.isEasy then
			-- A new player joined.
			disband(squad)
			continue
		end
		for _, member in squad.members do
			if BotWalk.isLost(member.mech) then
				disband(squad)
				break
			end
		end
	end
	if #squads < wanted and now >= nextAt then
		nextAt = now + (every or random:NextNumber(COME_AFTER_MIN, COME_AFTER_MAX))
		add(hangar, now)
	end
	for _, squad in squads do
		for lane, member in squad.members do
			if member.leaveAt and now >= member.leaveAt then
				member.leaveAt = nil
				-- Some docks stand beside their airlock, and a mech that comes in at a slant gets stuck on the door.
				local via = { outside(squad.airlock, lane, hangar) }
				BotWalk.start(member.mech, spotIn(squad.airlock, lane, hangar) * member.lift, via)
			end
		end
	end
end

-- How many squads of bots are built and can go up without stopping the server.
function BotSquads.ready(): number
	return #squads
end

-- How many squads of bots have a mech in their airlock. Never one in a hangar with a yard.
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
-- Bots that are still on their way are put in their airlock. In a hangar with a yard they stay out of the world until the launch puts them on their lifts.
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
			-- In a hangar with a yard, the launch brings them into the world, on their lifts.
			if not isHiding(hangar) and not ArenaLaunch.isAboard(squad.airlock, mech) then
				mech:PivotTo(spotIn(squad.airlock, lane, hangar) * member.lift)
			end
			mech:SetAttribute("InMatch", true)
			mech:SetAttribute("Ceiling", Dome.ceiling())
			-- Not when it is built: in a hangar with a yard that is during the last fight, and the break after it forgets
			-- everything counted in that one.
			Fights.unrank(mech)
			fighting[mech] = { squad = squad.number, name = member.name }
			table.insert(mechs, mech)
		end
		table.insert(ready, { airlock = squad.airlock, mechs = mechs })
	end
	table.clear(squads)
	return ready
end

-- Lets the bots go once the lifts are up. `targets` returns the mechs that a squad may fight. With `isEasy`, none of them
-- aims well or flies, because a new player has no flak.
function BotSquads.start(targets: (squad: number) -> { Model }, isEasy: boolean)
	for mech, bot in fighting do
		local root = mech.PrimaryPart
		if mech.Parent and root then
			root.Anchored = false
			local roll = random:NextNumber()
			Bots.add(mech, if isEasy then BotBrain.easySkill(roll) else BotBrain.skill(roll), function()
				return targets(bot.squad)
			end, false, isEasy)
		end
	end
end

-- Takes a squad of bots out of the running match, to make room for players who come late: the one that has dealt the
-- least damage of those that still have a working mech. `dealt` is what one mech has dealt. Returns whether there was
-- one.
function BotSquads.sendOff(dealt: (mech: Model) -> number): boolean
	local totals: { [number]: number } = {}
	local working: { [number]: boolean } = {}
	for mech, bot in fighting do
		totals[bot.squad] = (totals[bot.squad] or 0) + dealt(mech)
		if mech.Parent then
			working[bot.squad] = true
		end
	end
	local least: number? = nil
	for squad in working do
		-- Of two that dealt the same, the one with the lower number goes.
		if not least or totals[squad] < totals[least] or (totals[squad] == totals[least] and squad < least) then
			least = squad
		end
	end
	if not least then
		return false
	end
	for mech, bot in table.clone(fighting) do
		if bot.squad == least then
			fighting[mech] = nil
			Fights.forget(mech)
			if mech.Parent then
				Leaving.remove(mech)
			end
			BotPilots.remove(mech)
		end
	end
	return true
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
