--!strict
-- Drives mechs without a pilot: they walk up to the nearest enemy, circle it and shoot, and pick up Scrap and repair
-- when nobody is in sight. A bot goes through the same weapons, damage, repairs and movement as a player's mech, and
-- only its skill makes it easier or harder.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Aim = require(ReplicatedStorage.Shared.Aim)
local Boost = require(ReplicatedStorage.Shared.Boost)
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local Pace = require(ReplicatedStorage.Shared.Pace)
local Parts = require(ReplicatedStorage.Shared.Parts)
local PunchReach = require(ReplicatedStorage.Shared.PunchReach)
local Saw = require(ReplicatedStorage.Shared.Saw)
local WeaponPick = require(ReplicatedStorage.Shared.WeaponPick)
local ArenaWays = require(script.Parent.ArenaWays)
local BotBrain = require(script.Parent.BotBrain)
local Detour = require(script.Parent.Detour)
local Fire = require(script.Parent.Remotes.Fire)
local MechHealth = require(script.Parent.MechHealth)
local Scavenging = require(script.Parent.Scavenging)
local Weapons = require(script.Parent.Weapons)

local Bots = {}

type Bot = {
	skill: BotBrain.Skill,
	targets: () -> { Model },
	target: Model?,
	-- Since when it sees its target.
	seenAt: number?,
	-- Goes up each time it starts firing, like a player pressing the trigger.
	press: number,
	firing: boolean,
	-- The kind of gun it uses now, and since when.
	kind: string?,
	kindAt: number,
	-- The part it shoots at, how far off its aim is, and when it picks both again.
	aimPart: BasePart?,
	aimOff: Vector3,
	aimAgainAt: number,
	direction: Vector3,
	facing: Vector3?,
	side: number,
	-- Whether it drives ahead (1) or backward (-1) while it weaves on wheels or tracks, and until when it has to go ahead,
	-- because it backed into something.
	gear: number,
	aheadUntil: number,
	-- Where it last got anywhere, and until when it backs out of a dead end.
	movedFrom: Vector3,
	movedAt: number,
	backOutUntil: number,
	-- Since when a melee bot is on its enemy and hitting it.
	onSince: number?,
	-- Whether it holds the boost key, and its boost meter.
	boosts: boolean,
	meter: Boost.Meter,
	-- How it gets around what is in its way, and the last try if that one gave up.
	detour: Detour.Detour?,
	failed: Detour.Detour?,
	-- Until when it leaves Scrap alone, because it got stuck on the way to some.
	noLootUntil: number,
	-- Whether it stands its ground and only turns and shoots.
	stays: boolean,
}

-- Seconds between decisions, the same as a player holding the trigger.
local THINK_EVERY = 0.1
local AIM_AGAIN_AFTER = 0.7
-- A bot with several kinds of gun moves on to the next one after this many seconds, long enough for a slow one to fire.
local SWITCH_AFTER = 5
-- A bot that moves less than this many studs in this many seconds is stuck.
local STUCK_STUDS, STUCK_AFTER = 8, 2
local BACK_OUT_FOR = 1.5
-- How far a bot walks for Scrap, in studs, and for how long it gives up on Scrap it couldn't get to.
local LOOT_REACH, NO_LOOT_FOR = 500 * Pace, 10
-- A repair only starts this long after the last hit, and while the mech stands still, in studs per second.
local CALM_AFTER, STILL = 3, 3

local bots: { [Model]: Bot } = {}
local random = Random.new()

-- How far off it wants to be and whether it fights up close, by what is still on the mech, see `BotBrain.range`.
local function rangeOf(mech: Model): (number, boolean)
	local parts: { BotBrain.Fitted } = {}
	for _, block in mech:GetChildren() do
		local part = Parts.list[block.Name]
		if part then
			table.insert(parts, { cut = part.cut, gun = part.gun })
		end
	end
	return BotBrain.range(parts)
end

-- Whether the mech is right against its target.
local function isAgainst(mech: Model, target: Model): boolean
	local frame, size = mech:GetBoundingBox()
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { target }
	return #workspace:GetPartBoundsInBox(frame, size + Vector3.one * 2 * Saw.REACH, params) > 0
end

-- Whether a melee bot is on its enemy and hitting it, which is where it wants to stand.
local function isOnEnemy(mech: Model, target: Model, isMelee: boolean): boolean
	local spentAt = mech:GetAttribute("EnergySpentAt")
	local sinceHit = if typeof(spentAt) == "number" then workspace:GetServerTimeNow() - spentAt else math.huge
	return BotBrain.isHitting(isMelee, sinceHit) and isAgainst(mech, target)
end

local function canSee(mech: Model, from: Vector3, target: Model, to: Vector3): boolean
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mech }
	local hit = workspace:Raycast(from, to - from, params)
	return hit == nil or hit.Instance:IsDescendantOf(target)
end

local function anyPart(target: Model): BasePart?
	local parts: { BasePart } = {}
	for _, block in target:GetChildren() do
		if block:IsA("BasePart") and block:GetAttribute("Index") ~= nil then
			-- Cubes can share a block, and each of them counts.
			local cubes = block:GetAttribute("Cubes")
			for _ = 1, if typeof(cubes) == "number" then cubes else 1 do
				table.insert(parts, block)
			end
		end
	end
	return if #parts > 0 then parts[random:NextInteger(1, #parts)] else nil
end

local function holdFire(mech: Model, bot: Bot)
	if bot.firing then
		bot.firing = false
		Weapons.release(mech)
	end
end

-- Holds the boost key or lets go of it. Everyone sees its thrusters burn, as they do for a player.
local function boost(mech: Model, bot: Bot, on: boolean)
	if bot.boosts ~= on then
		bot.boosts = on
		mech:SetAttribute("Thrusting", on or nil)
	end
end

-- The kind of weapon it uses on a target it aims at `at`, or nothing when none can get there. It punches when an arm can,
-- and otherwise takes turns with the guns that suit the target, as a player switches between them.
local function weaponFor(mech: Model, bot: Bot, target: Model, at: Vector3, now: number): string?
	local root, body = mech.PrimaryPart, target.PrimaryPart
	if not root or not body then
		return nil
	end
	for _, block in mech:GetChildren() do
		local part = Parts.list[block.Name]
		if part and part.gun and part.gun.punch and block:IsA("BasePart") and PunchReach.find(mech, block, at) then
			return Parts.jobs[block.Name]
		end
	end
	local velocity = body.AssemblyLinearVelocity
	local isStill = Vector3.new(velocity.X, 0, velocity.Z).Magnitude < STILL
	local distance = (at - root.Position).Magnitude
	local kinds = WeaponPick.suited(WeaponPick.ids(mech), distance, isStill, Weapons.isAirborne(target))
	if not bot.kind or not table.find(kinds, bot.kind) then
		bot.kind, bot.kindAt = kinds[1], now
	elseif now - bot.kindAt >= SWITCH_AFTER then
		bot.kind, bot.kindAt = WeaponPick.step(kinds, bot.kind, 1), now
	end
	return if #kinds > 0 then bot.kind else nil
end

local function shoot(mech: Model, bot: Bot, target: Model, distance: number, now: number)
	local part = bot.aimPart
	if not part or part.Parent ~= target or now >= bot.aimAgainAt then
		part = anyPart(target)
		bot.aimPart = part
		bot.aimAgainAt = now + AIM_AGAIN_AFTER
		local function off(): number
			return BotBrain.miss(bot.skill, distance, random:NextNumber(-1, 1))
		end
		bot.aimOff = Vector3.new(off(), off(), off())
	end
	if not part then
		return
	end
	local kind = weaponFor(mech, bot, target, part.Position + bot.aimOff, now)
	if not kind then
		holdFire(mech, bot)
		return
	end
	if not bot.firing then
		bot.firing = true
		bot.press += 1
	end
	mech:SetAttribute("Weapon", kind)
	Fire.show(Weapons.fire(mech, part.Position + bot.aimOff, bot.press))
end

-- Stands still and repairs while that makes sense. Returns whether it does.
local function rest(mech: Model, bot: Bot, root: BasePart, sees: boolean, now: number): boolean
	local isRepairing = mech:GetAttribute("Repairing") == true
	if isRepairing and not sees then
		return true
	elseif isRepairing then
		Scavenging.toggleRepair(mech)
		return false
	end
	local isSafe = not sees and not MechHealth.hitSince(mech, now - CALM_AFTER)
	if not BotBrain.wantsRepair(bot.skill, MechHealth.condition(mech), Scavenging.held(mech), isSafe) then
		return false
	end
	local velocity = root.AssemblyLinearVelocity
	if Vector3.new(velocity.X, 0, velocity.Z).Magnitude < STILL then
		Scavenging.toggleRepair(mech)
	end
	return true
end

local function think(mech: Model, bot: Bot, now: number)
	local root = mech.PrimaryPart
	if not root then
		return
	end
	local position = root.Position
	if MechDrive.tipWait(mech) then
		-- It lies on its side. It gets up as soon as a player could, and hasn't walked into a dead end meanwhile.
		MechDrive.getUp(mech)
		bot.movedFrom, bot.movedAt = position, now
	end
	local distances: { [Model]: number } = {}
	for _, other in bot.targets() do
		-- Players can't see a cloaked mech either.
		if other ~= mech and other.PrimaryPart and other:GetAttribute("Cloaked") ~= true then
			distances[other] = (other.PrimaryPart.Position - position).Magnitude
		end
	end
	local target = BotBrain.pick(distances, bot.target)
	if target ~= bot.target then
		bot.target, bot.seenAt = target, nil
	end
	local body = target and target.PrimaryPart
	local sees = target ~= nil and body ~= nil and canSee(mech, position, target, body.Position)
	bot.seenAt = if sees then bot.seenAt or now else nil
	local goal = if body then body.Position else nil
	if not sees and not bot.stays and now >= bot.noLootUntil then
		goal = Scavenging.nearest(position, LOOT_REACH) or goal
	end
	local isResting = rest(mech, bot, root, sees, now)
	if not goal or isResting then
		bot.direction, bot.facing = Vector3.zero, nil
		boost(mech, bot, false)
		bot.movedFrom, bot.movedAt = position, now
		holdFire(mech, bot)
		return
	end

	local distance = (goal - position).Magnitude
	-- Rock and wrecks can stand between it and its goal, so it goes from one free spot to the next. In a fight it faces its
	-- target.
	local isFighting = bot.stays or (sees and distance <= rangeOf(mech))
	local spot = if isFighting then goal else ArenaWays.toward(mech, position, goal, now) or goal
	local far = (spot - position).Magnitude
	local x, z = Aim.toward(spot.X - position.X, spot.Z - position.Z)
	local toward = if x and z then Vector3.new(x, 0, z) else root.CFrame.LookVector
	bot.facing = if x then toward else nil
	local range, isMelee = rangeOf(mech)
	local ahead, aside = 1, 0
	if now < bot.backOutUntil then
		ahead, aside = -0.7, bot.side * 0.7
	elseif sees then
		ahead, aside = BotBrain.walk(distance, range, bot.side, isMelee)
	end
	bot.direction = toward * ahead + Vector3.new(-toward.Z, 0, toward.X) * aside
	if sees and not isMelee and distance <= range and now >= bot.backOutUntil and Detour.needed(mech) then
		bot.gear = if now < bot.aheadUntil then 1 else BotBrain.gear(distance, range, bot.gear)
		local along, across = BotBrain.weave(bot.side, bot.gear)
		local facing = toward * along + Vector3.new(-toward.Z, 0, toward.X) * across
		bot.direction, bot.facing = facing * bot.gear, facing
	else
		bot.gear = 1
	end
	local isOn = sees and target ~= nil and isOnEnemy(mech, target, isMelee)
	bot.onSince = if isOn then bot.onSince or now else nil
	if bot.stays then
		bot.direction = Vector3.zero
	elseif isOn or (position - bot.movedFrom).Magnitude > STUCK_STUDS then
		bot.movedFrom, bot.movedAt = position, now
		if bot.onSince and now - bot.onSince > bot.skill.holds and now >= bot.backOutUntil then
			bot.backOutUntil, bot.onSince = now + BACK_OUT_FOR, nil
		end
	elseif now - bot.movedAt > STUCK_AFTER then
		bot.side = -bot.side
		if not Detour.isClear(mech, root, toward, far, target) then
			bot.detour = Detour.start(mech, root, toward, bot.side, now, bot.detour or bot.failed)
		elseif bot.gear < 0 then
			-- Something is behind it, so backing out would only push into that.
			bot.aheadUntil = now + BACK_OUT_FOR
		else
			bot.backOutUntil = now + BACK_OUT_FOR
		end
		bot.noLootUntil = now + NO_LOOT_FOR
		bot.movedFrom, bot.movedAt = position, now
	end
	local detour = bot.detour
	if detour then
		local along, facing, isClear = Detour.step(detour, mech, root, toward, far, now, target)
		if along and facing then
			bot.direction, bot.facing = along, facing
		else
			bot.detour, bot.failed = nil, if isClear then nil else detour
		end
	end

	local isClosingIn = sees and isMelee and not bot.stays and not bot.detour and now >= bot.backOutUntil
	local strafes = mech:GetAttribute("Steer") == "strafe"
	boost(mech, bot, BotBrain.boosts(isClosingIn, distance, strafes, bot.meter.left, bot.boosts))

	if target and bot.seenAt and now - bot.seenAt >= bot.skill.reaction then
		shoot(mech, bot, target, distance, now)
	else
		holdFire(mech, bot)
	end
end

-- Starts driving a mech that is in the world. `targets` returns the mechs it may fight, and it can be in there itself.
-- With `stays`, it never leaves its spot.
function Bots.add(mech: Model, skill: BotBrain.Skill, targets: () -> { Model }, stays: boolean?)
	local root = mech.PrimaryPart
	assert(root, "The mech has no root")
	root:SetNetworkOwner(nil)
	bots[mech] = {
		skill = skill,
		targets = targets,
		target = nil,
		seenAt = nil,
		press = 0,
		firing = false,
		kind = nil,
		kindAt = 0,
		aimPart = nil,
		aimOff = Vector3.zero,
		aimAgainAt = 0,
		direction = Vector3.zero,
		facing = nil,
		side = if random:NextNumber() < 0.5 then 1 else -1,
		gear = 1,
		aheadUntil = 0,
		movedFrom = root.Position,
		movedAt = os.clock(),
		backOutUntil = 0,
		onSince = nil,
		boosts = false,
		meter = Boost.new(),
		detour = nil,
		failed = nil,
		noLootUntil = 0,
		stays = stays == true,
	}
	mech.Destroying:Once(function()
		bots[mech] = nil
		ArenaWays.forget(mech)
		MechDrive.forget(mech)
	end)
end

local sinceThought = 0
RunService.PreSimulation:Connect(function(seconds)
	sinceThought += seconds
	if sinceThought >= THINK_EVERY then
		sinceThought = 0
		-- A shot can destroy another bot, so this goes through a copy.
		for mech, bot in table.clone(bots) do
			if bots[mech] == bot then
				think(mech, bot, os.clock())
			end
		end
	end
	for mech, bot in bots do
		local sprints = Boost.step(bot.meter, seconds, bot.boosts, bot.direction.Magnitude > 0.1)
		MechDrive.step(mech, bot.direction, seconds, bot.boosts, bot.facing, sprints)
	end
end)

return Bots
