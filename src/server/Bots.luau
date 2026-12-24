--!strict
-- Drives mechs without a pilot: they walk or fly up to the nearest enemy, circle it and shoot, and pick up Scrap and
-- repair when nobody is in sight. A bot goes through the same weapons, damage, repairs and movement as a player's mech,
-- and only its skill makes it easier or harder.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Aim = require(ReplicatedStorage.Shared.Aim)
local Flight = require(ReplicatedStorage.Shared.Flight)
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local Pace = require(ReplicatedStorage.Shared.Pace)
local Parts = require(ReplicatedStorage.Shared.Parts)
local PunchReach = require(ReplicatedStorage.Shared.PunchReach)
local WeaponPick = require(ReplicatedStorage.Shared.WeaponPick)
local ArenaWays = require(script.Parent.ArenaWays)
local BotBrain = require(script.Parent.BotBrain)
local Detour = require(script.Parent.Detour)
local Dome = require(script.Parent.Dome)
local Fire = require(script.Parent.Remotes.Fire)
local MechHealth = require(script.Parent.MechHealth)
local Scavenging = require(script.Parent.Scavenging)
local Weapons = require(script.Parent.Weapons)

local Bots = {}

type Bot = {
	skill: BotBrain.Skill,
	targets: () -> { Model },
	target: Model?,
	-- Since when it sees its target, when it last did, and whether it did a moment ago.
	seenAt: number?,
	sawAt: number,
	saw: boolean,
	-- The part it sees while the middle of its target is hidden.
	seenPart: BasePart?,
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
	-- Where the small area is that it hasn't left since then.
	cagedFrom: Vector3,
	cagedAt: number,
	-- Where it last got anywhere, and until when it backs out of a dead end.
	movedFrom: Vector3,
	movedAt: number,
	backOutUntil: number,
	-- Until when it waits for its target to come out from behind a wreck.
	waitUntil: number,
	-- How it gets around what is in its way, and the last try if that one gave up.
	detour: Detour.Detour?,
	failed: Detour.Detour?,
	-- Until when it leaves Scrap alone, because it got stuck on the way to some.
	noLootUntil: number,
	-- Whether it stands its ground and only turns and shoots.
	stays: boolean,
	-- How high over the ground it flies, or nothing for one that never flies.
	cruise: number?,
	-- The keys it holds to fly, whether it rises on the spot first, and whether its thrusters carry it now.
	jumping: boolean,
	sinking: boolean,
	rises: boolean,
	lifting: boolean,
}

-- Seconds between decisions, the same as a player holding the trigger.
local THINK_EVERY = 0.1
local AIM_AGAIN_AFTER = 0.7
-- A bot with several kinds of gun moves on to the next one after this many seconds, long enough for a slow one to fire.
local SWITCH_AFTER = 5
-- A bot that moves less than this many studs in this many seconds is stuck. So is one that sees no enemy and gets less than
-- this share of its speed ahead, because it slides along a wreck.
local STUCK_STUDS, STUCK_AFTER, SLIDING = 8, 2, 0.25
local BACK_OUT_FOR = 1.5
-- Wheels and tracks get this many seconds to turn along an obstacle before they can count as stuck there. The faster a mech
-- is, the more studs it has to get in the time above, and turning takes up most of that.
local TURN_FOR = 4
-- One that moves back and forth between wrecks isn't stuck by that. So when it sees its target and doesn't get this many
-- studs away in this many seconds, it goes straight toward it for a while.
local CAGE, CAGED_AFTER, LEAVE_FOR = 40, 6, 3
-- How often a bot that can't see its target waits for it instead of going around, from 0 to 1, for how many seconds, and
-- for how many seconds after that it never does.
local WAITS, WAIT_FOR, WAIT_AGAIN = 0.5, 4, 10
-- How close a mech without guns gets, so its blades touch.
local TOUCHING = 10
-- How far a bot walks for Scrap, in studs, and for how long it gives up on Scrap it couldn't get to.
local LOOT_REACH, NO_LOOT_FOR = 500 * Pace, 10
-- How many parts of a target it looks for at a time when its middle is hidden.
local GLANCES = 4
-- A target that was hidden for at most this many seconds doesn't surprise it.
local FORGET_AFTER = 2
-- A repair only starts this long after the last hit, and while the mech stands still, in studs per second.
local CALM_AFTER, STILL = 3, 3
-- A flying bot looks for higher ground and walls this far ahead, so it has time to get over them. It looks down from
-- this far above its middle, in studs. Roblox casts no block longer than 512.
local FLY_LOOK, LOOK_FROM = 500, 300
-- The longest ray down to the ground, and the longest shape cast that Roblox allows.
local FAR_DOWN, FARTHEST = 4000, 1024

local bots: { [Model]: Bot } = {}
local random = Random.new()

-- How far every gun on the mech can shoot, so it stands where all of them hit.
local function rangeOf(mech: Model): number
	local range = math.huge
	for _, block in mech:GetChildren() do
		local part = Parts.list[block.Name]
		if part and part.gun then
			range = math.min(range, part.gun.range)
		end
	end
	return if range == math.huge then TOUCHING else range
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

-- Whether it sees its target: the middle, or else a part that sticks out from behind a wreck. It tries the part it saw last,
-- and then a few by chance. It looks ten times a second, so it soon finds one that shows.
local function look(mech: Model, bot: Bot, from: Vector3, target: Model, body: BasePart): boolean
	local last = bot.seenPart
	bot.seenPart = nil
	if canSee(mech, from, target, body.Position) then
		return true
	elseif last and last.Parent == target and canSee(mech, from, target, last.Position) then
		bot.seenPart = last
		return true
	end
	local children = target:GetChildren()
	for _ = 1, GLANCES do
		local block = children[random:NextInteger(1, #children)]
		if block and block:IsA("BasePart") and block:GetAttribute("Index") ~= nil then
			if canSee(mech, from, target, block.Position) then
				bot.seenPart = block
				return true
			end
		end
	end
	return false
end

local function holdFire(mech: Model, bot: Bot)
	if bot.firing then
		bot.firing = false
		Weapons.release(mech)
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
	-- With its middle hidden, the part it sees is the only one it can hit for sure.
	local isHidden = bot.seenPart ~= nil and part ~= bot.seenPart
	if not part or part.Parent ~= target or isHidden or now >= bot.aimAgainAt then
		part = bot.seenPart or anyPart(target)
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

-- The height of the highest ground or wall under a mech and ahead of it, the way it goes. Other mechs don't count.
local function groundHeight(mech: Model, root: BasePart, direction: Vector3): number?
	local skip: { Instance } = { mech }
	local mechs, dome = workspace:FindFirstChild("Mechs"), Dome.model()
	if mechs then
		table.insert(skip, mechs)
	end
	if dome then
		table.insert(skip, dome)
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = skip
	params.RespectCanCollide = true
	params.CollisionGroup = "Mechs"
	local under = workspace:Raycast(root.Position, Vector3.yAxis * -FAR_DOWN, params)
	local height = if under then under.Position.Y else nil
	if direction.Magnitude > 0.1 then
		-- One strip from its middle on, as wide as the mech, so not even a thin wall slips through.
		local way = direction.Unit
		local size = mech:GetExtentsSize()
		local wide = math.max(size.X, size.Z)
		-- Under a crane or a hanging wreck it looks from below that, or it would take the top of it for the ground, rise and
		-- press against its underside.
		local up = Vector3.yAxis * LOOK_FROM
		local roof = workspace:Blockcast(CFrame.new(root.Position), Vector3.new(wide, 1, wide), up, params)
		local above = if roof then math.max(roof.Distance - 1, 0) else LOOK_FROM
		local from = root.Position + way * FLY_LOOK / 2 + Vector3.yAxis * above
		local down = Vector3.yAxis * -FARTHEST
		local ahead = workspace:Blockcast(CFrame.lookAlong(from, way), Vector3.new(wide, 1, FLY_LOOK), down, params)
		if ahead then
			height = math.max(height or ahead.Position.Y, ahead.Position.Y)
		end
	end
	return height
end

-- Picks the keys it flies with. Without thrusters that can still lift it, it holds none and stays on the ground.
local function fly(mech: Model, bot: Bot, root: BasePart)
	bot.jumping, bot.sinking, bot.rises = false, false, false
	local lift = mech:GetAttribute("Fly")
	if not bot.cruise or typeof(lift) ~= "number" or not Flight.canFly(lift) then
		return
	end
	local ground = groundHeight(mech, root, bot.direction)
	if not ground then
		return
	end
	local height, ceiling = mech:GetAttribute("Height"), mech:GetAttribute("Ceiling")
	assert(typeof(height) == "number", "Missing mech attribute Height")
	local feet = root.Position.Y - height
	local room = if typeof(ceiling) == "number" then ceiling - feet else math.huge
	bot.jumping, bot.sinking = BotBrain.fly(feet - ground, bot.cruise, room)
	-- The other half of what it looks at is for slowing down.
	local speed = mech:GetAttribute("Speed")
	assert(typeof(speed) == "number", "Missing mech attribute Speed")
	bot.rises = bot.jumping and BotBrain.risesFirst(feet - ground, lift, speed, FLY_LOOK / 2)
end

-- It has a reason to be where it is, so it isn't stuck.
local function standsWell(bot: Bot, position: Vector3, now: number)
	bot.movedFrom, bot.movedAt = position, now
	bot.cagedFrom, bot.cagedAt = position, now
end

local function isTurning(detour: Detour.Detour?, now: number): boolean
	return detour ~= nil and not detour.turned and now < detour.endsAt - detour.lasts + TURN_FOR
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
		standsWell(bot, position, now)
	end
	fly(mech, bot, root)
	if bot.rises then
		standsWell(bot, position, now)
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
	local sees = target ~= nil and body ~= nil and look(mech, bot, position, target, body)
	if sees then
		bot.seenAt, bot.sawAt = bot.seenAt or now, now
	elseif bot.saw then
		-- It stepped behind a corner while it circled, so it steps back out.
		bot.side = -bot.side
	elseif now - bot.sawAt > FORGET_AFTER then
		bot.seenAt = nil
	end
	bot.saw = sees
	local goal = if body then body.Position else nil
	if not sees and not bot.stays and now >= bot.noLootUntil then
		goal = Scavenging.nearest(position, LOOT_REACH) or goal
	end
	local isHunting = body ~= nil and not sees and goal == body.Position
	local isResting = rest(mech, bot, root, sees, now)
	if not goal or isResting then
		bot.direction, bot.facing = Vector3.zero, nil
		standsWell(bot, position, now)
		holdFire(mech, bot)
		return
	end

	local distance = (goal - position).Magnitude
	-- Rock and wrecks can stand between it and its goal, so it goes from one free spot to the next. In a fight it faces its
	-- target. One in the air flies over all of it.
	local isFighting = bot.stays or (sees and distance <= rangeOf(mech))
	local spot = if isFighting or MechDrive.isFlying(mech)
		then goal
		else ArenaWays.toward(mech, position, goal, now) or goal
	local far = (spot - position).Magnitude
	local x, z = Aim.toward(spot.X - position.X, spot.Z - position.Z)
	local toward = if x and z then Vector3.new(x, 0, z) else root.CFrame.LookVector
	bot.facing = if x then toward else nil
	local range = rangeOf(mech)
	local ahead, aside = 1, 0
	if now < bot.backOutUntil then
		ahead, aside = -0.7, bot.side * 0.7
	elseif sees and now >= bot.aheadUntil then
		ahead, aside = BotBrain.walk(distance, range, bot.side)
	end
	bot.direction = toward * ahead + Vector3.new(-toward.Z, 0, toward.X) * aside
	local isFreeing = now < bot.backOutUntil or now < bot.aheadUntil
	if sees and distance <= range and not isFreeing and Detour.needed(mech) then
		bot.gear = BotBrain.gear(distance, range, bot.gear)
		local along, across = BotBrain.weave(bot.side, bot.gear)
		local facing = toward * along + Vector3.new(-toward.Z, 0, toward.X) * across
		bot.direction, bot.facing = facing * bot.gear, facing
	else
		bot.gear = 1
	end
	local speed = mech:GetAttribute("Speed")
	assert(typeof(speed) == "number", "Missing mech attribute Speed")
	if (position - bot.cagedFrom).Magnitude > CAGE then
		bot.cagedFrom, bot.cagedAt = position, now
	elseif sees and now - bot.cagedAt > CAGED_AFTER then
		bot.detour, bot.failed, bot.backOutUntil = nil, nil, 0
		bot.aheadUntil = now + LEAVE_FOR
		standsWell(bot, position, now)
	end
	local least = if sees then STUCK_STUDS else math.max(STUCK_STUDS, speed * STUCK_AFTER * SLIDING)
	if bot.stays then
		bot.direction = Vector3.zero
	elseif (position - bot.movedFrom).Magnitude > least or isTurning(bot.detour, now) then
		bot.movedFrom, bot.movedAt = position, now
	elseif now - bot.movedAt > STUCK_AFTER then
		local failed = bot.detour or bot.failed
		local waits = not failed and now - bot.waitUntil > WAIT_AGAIN and random:NextNumber() < WAITS
		-- Two bots that both hunt each other around a wreck would never meet if both always went the same way around.
		bot.side = if failed or random:NextNumber() < 0.5 then -bot.side else bot.side
		if not Detour.isClear(mech, root, toward, far, target) then
			if waits and isHunting then
				bot.waitUntil = now + WAIT_FOR
			else
				bot.detour = Detour.start(mech, root, toward, bot.side, now, failed)
			end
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

	-- TEMPORARY, for the test copy only: what it is up to, for the lines of the fight test.
	local off, step, way = goal - position, spot - position, bot.direction
	mech:SetAttribute(
		"BotDebug",
		`goal {off.X // 1} {off.Y // 1} {off.Z // 1} ({if body and goal == body.Position then (target and target.Name) else "Scrap"}), next spot {step.X // 1} {step.Z // 1}, goes {math.round(
			way.X * 10
		) / 10} {math.round(way.Z * 10) / 10}, {if sees
			then `sees it for {math.round((now - (bot.seenAt or now)) * 10) / 10} s`
			else "sees nothing"}, range {math.min(rangeOf(mech), 9999) // 1}, {if bot.detour
			then "detour"
			else "no detour"}, no loot for {math.max(bot.noLootUntil - now, 0) // 1} s, fires {bot.firing}`
	)
	if now < bot.waitUntil and not sees then
		bot.direction = Vector3.zero
		standsWell(bot, position, now)
	end

	if target and sees and bot.seenAt and now - bot.seenAt >= bot.skill.reaction then
		shoot(mech, bot, target, distance, now)
	else
		holdFire(mech, bot)
	end
end

-- Starts driving a mech that is in the world. `targets` returns the mechs it may fight, and it can be in there itself.
-- With `stays`, it never leaves its spot. With `walks`, it never flies, whatever thrusters it has.
function Bots.add(mech: Model, skill: BotBrain.Skill, targets: () -> { Model }, stays: boolean?, walks: boolean?)
	local root = mech.PrimaryPart
	assert(root, "The mech has no root")
	root:SetNetworkOwner(nil)
	bots[mech] = {
		skill = skill,
		targets = targets,
		target = nil,
		seenAt = nil,
		sawAt = 0,
		saw = false,
		seenPart = nil,
		waitUntil = -math.huge,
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
		cagedFrom = root.Position,
		cagedAt = os.clock(),
		movedFrom = root.Position,
		movedAt = os.clock(),
		backOutUntil = 0,
		detour = nil,
		failed = nil,
		noLootUntil = 0,
		stays = stays == true,
		cruise = if stays or walks then nil else BotBrain.cruise(random:NextNumber()),
		jumping = false,
		sinking = false,
		rises = false,
		lifting = false,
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
		local direction = if bot.rises then Vector3.zero else bot.direction
		MechDrive.step(mech, direction, seconds, false, bot.facing, false, bot.jumping, bot.sinking)
		-- Players see the flames, as under a player's flyer.
		local lifting = MechDrive.isFlying(mech)
		if lifting ~= bot.lifting then
			bot.lifting = lifting
			mech:SetAttribute("Lifting", lifting or nil)
		end
	end
end)

return Bots
