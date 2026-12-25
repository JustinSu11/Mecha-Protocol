--!strict
-- Drives mechs without a pilot: they walk or fly up to the nearest enemy, circle it and shoot. A badly hurt
-- one looks for a weak enemy, because a kill repairs it. A bot goes through the same weapons, damage and movement as a
-- player's mech, and only its skill makes it easier or harder.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Aim = require(ReplicatedStorage.Shared.Aim)
local Boost = require(ReplicatedStorage.Shared.Boost)
local Flight = require(ReplicatedStorage.Shared.Flight)
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local Pace = require(ReplicatedStorage.Shared.Pace)
local Parts = require(ReplicatedStorage.Shared.Parts)
local PunchReach = require(ReplicatedStorage.Shared.PunchReach)
local Saw = require(ReplicatedStorage.Shared.Saw)
local Steering = require(ReplicatedStorage.Shared.Steering)
local WeaponPick = require(ReplicatedStorage.Shared.WeaponPick)
local ArenaStorm = require(script.Parent.ArenaStorm)
local ArenaWays = require(script.Parent.ArenaWays)
local BotBrain = require(script.Parent.BotBrain)
local Detour = require(script.Parent.Detour)
local Dome = require(script.Parent.Dome)
local Fire = require(script.Parent.Remotes.Fire)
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
	-- The weapon of its target that a melee bot goes for, once it is close.
	weapon: BasePart?,
	aimOff: Vector3,
	aimAgainAt: number,
	direction: Vector3,
	facing: Vector3?,
	side: number,
	-- Whether it drives ahead (1) or backward (-1) on wheels or tracks, while it weaves or lines up with its enemy, and
	-- until when it has to go ahead, because it backed into something.
	gear: number,
	aheadUntil: number,
	-- Where the small area is that it hasn't left since then.
	cagedFrom: Vector3,
	cagedAt: number,
	-- Where it last got anywhere, and until when it backs out of a dead end.
	movedFrom: Vector3,
	movedAt: number,
	backOutUntil: number,
	-- Since when a melee bot is on its enemy and hitting it.
	onSince: number?,
	-- How one on wheels or tracks wanted to go while it chases its enemy, the newest course first, and which way it goes for
	-- that now, in radians, and how fast that turns.
	courses: { Vector3 },
	heading: number?,
	turning: number,
	-- Whether it holds the boost key, and its boost meter.
	boosts: boolean,
	meter: Boost.Meter,
	-- Until when it waits for its target to come out from behind a wreck.
	waitUntil: number,
	-- How it gets around what is in its way, and the last try if that one gave up.
	detour: Detour.Detour?,
	failed: Detour.Detour?,
	-- Whether it stands its ground and only turns and shoots.
	stays: boolean,
	-- Whether it is on its way back into the closing circle.
	returns: boolean,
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
-- How many parts of a target it looks for at a time when its middle is hidden.
local GLANCES = 4
-- A target that was hidden for at most this many seconds doesn't surprise it.
local FORGET_AFTER = 2
-- Slower than this counts as standing still, in studs per second.
local STILL = 3
-- A flying bot looks for higher ground and walls this far ahead, so it has time to get over them. It looks down from
-- this far above its middle, in studs. Roblox casts no block longer than 512.
local FLY_LOOK, LOOK_FROM = 500, 300
-- A melee bot this many studs from the middle of its enemy goes for what is left of it.
local CLOSE = 400
-- The longest ray down to the ground, and the longest shape cast that Roblox allows.
local FAR_DOWN, FARTHEST = 4000, 1024
-- Blades and fists don't reach up to a mech that flies, so for a melee bot on the ground it counts as this many times as
-- far away.
local OVERHEAD = 4
-- It drives at full speed once it points this close at its enemy: the cosine of 30 degrees.
local AHEAD = math.cos(math.rad(30))
-- Thrusters that push a mech forward by less than this, in studs a second, aren't worth holding the key for.
local LEAST_PUSH = 5 * Pace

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

local function canSee(mech: Model, from: Vector3, target: Model, to: Vector3): boolean
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mech }
	local hit = workspace:Raycast(from, to - from, params)
	return hit == nil or hit.Instance:IsDescendantOf(target)
end

-- The spot on a part that is closest to `from`.
local function spotOn(block: BasePart, from: Vector3): Vector3
	local inside, half = block.CFrame:PointToObjectSpace(from), block.Size / 2
	return block.CFrame
		* Vector3.new(
			math.clamp(inside.X, -half.X, half.X),
			math.clamp(inside.Y, -half.Y, half.Y),
			math.clamp(inside.Z, -half.Z, half.Z)
		)
end

-- What is left of the target closest to `from`, and the closest spot on it. Nothing solid may be left around its middle.
-- With `weapons`, only its guns, blades and arms count.
local function closest(target: Model, from: Vector3, weapons: boolean): { part: BasePart, spot: Vector3 }?
	local best: { part: BasePart, spot: Vector3 }?, least = nil, math.huge
	for _, block in target:GetChildren() do
		local part = Parts.list[block.Name]
		local counts = not weapons or part ~= nil and (part.gun ~= nil or part.cut ~= nil)
		if counts and block:IsA("BasePart") and block:GetAttribute("Index") ~= nil then
			local at = spotOn(block, from)
			local away = (at - from).Magnitude
			if away < least then
				best, least = { part = block, spot = at }, away
			end
		end
	end
	return best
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
	-- With its middle hidden, the part it sees is the only one it can hit for sure. A melee bot goes for a weapon.
	local isHidden = not bot.weapon and bot.seenPart ~= nil and part ~= bot.seenPart
	if not part or part.Parent ~= target or isHidden or now >= bot.aimAgainAt then
		part = bot.weapon or bot.seenPart or anyPart(target)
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

-- How much of a mech's Power is left, from 0 to 1.
local function powerLeft(mech: Model): number
	local left = mech:GetAttribute("PowerLeft")
	return if typeof(left) == "number" then left else 1
end

-- It has a reason to be where it is, so it isn't stuck.
local function standsWell(bot: Bot, position: Vector3, now: number)
	bot.movedFrom, bot.movedAt = position, now
	bot.cagedFrom, bot.cagedAt = position, now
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

-- Steers a melee bot on wheels or tracks after an enemy that moves. `way` is the way to that one. Returns whether it needs
-- the boost.
local function chase(
	mech: Model,
	bot: Bot,
	root: BasePart,
	target: Model,
	way: Vector3,
	speed: number,
	push: number
): boolean
	local body = target.PrimaryPart
	local going = if body then body.AssemblyLinearVelocity else Vector3.zero
	local flat = Vector3.new(1, 0, 1)
	local top = speed * (if BotBrain.canBoost(bot.meter.left, bot.boosts, false) then Boost.SPEED else 1) + push
	local strafes = target:GetAttribute("Steer") == "strafe"
	table.insert(bot.courses, 1, BotBrain.chase(way * flat, going * flat, strafes, MechDrive.braking(mech), top))
	local wanted = BotBrain.late(bot.courses, bot.skill.lag, THINK_EVERY)
	local heading = math.atan2(-wanted.X, -wanted.Z)
	bot.turning = if bot.heading then BotBrain.turning(heading, bot.heading, bot.turning, THINK_EVERY) else 0
	bot.heading = heading
	local aim = heading + bot.turning * (BotBrain.LATE + bot.skill.lag)
	local facing = Vector3.new(-math.sin(aim), 0, -math.cos(aim))
	local fast = wanted:Dot(root.CFrame.LookVector)
	bot.direction, bot.facing = facing * math.clamp(fast / speed, 0, 1), facing
	return fast > speed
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
	local range, isMelee = rangeOf(mech)
	local isGrounded = isMelee and not MechDrive.isFlying(mech)
	local distances: { [Model]: number } = {}
	for _, other in bot.targets() do
		-- Players can't see a cloaked mech either.
		if other ~= mech and other.PrimaryPart and other:GetAttribute("Cloaked") ~= true then
			local away = (other.PrimaryPart.Position - position).Magnitude
			local felt = if isGrounded and MechDrive.isFlying(other) then away * OVERHEAD else away
			distances[other] = BotBrain.feelsLike(felt, powerLeft(mech), powerLeft(other))
		end
	end
	local target = BotBrain.pick(distances, bot.target)
	if target ~= bot.target then
		bot.target, bot.seenAt = target, nil
	end
	local body = target and target.PrimaryPart
	-- Outside the closing circle it walks back first, and only then fights on.
	local back = if bot.stays then nil else ArenaStorm.way(mech, bot.returns)
	bot.returns = back ~= nil
	local sees = not back and target ~= nil and body ~= nil and look(mech, bot, position, target, body)
	if sees then
		bot.seenAt, bot.sawAt = bot.seenAt or now, now
	elseif bot.saw and not back then
		-- It stepped behind a corner while it circled, so it steps back out.
		bot.side = -bot.side
	elseif now - bot.sawAt > FORGET_AFTER then
		bot.seenAt = nil
	end
	bot.saw = sees
	local goal = back or if body then body.Position else nil
	local isHunting = body ~= nil and not sees and goal == body.Position
	if not goal then
		bot.direction, bot.facing = Vector3.zero, nil
		boost(mech, bot, false)
		standsWell(bot, position, now)
		holdFire(mech, bot)
		return
	end

	local distance = (goal - position).Magnitude
	local at = goal
	local push = mech:GetAttribute("Push")
	local thrust = if typeof(push) == "Vector3" then -push.Z else 0
	local left = if sees and isMelee and target and distance <= CLOSE then closest(target, position, false) else nil
	if left and target then
		-- It takes its enemy's weapons first. While it hits it, it stays on one until that breaks off. An arm takes one that
		-- it reaches, or else whatever is closest: on the way around its enemy to a weapon it would hardly punch.
		local hasArms = range > BotBrain.TOUCHING
		local isOut = hasArms and bot.weapon and (spotOn(bot.weapon, position) - position).Magnitude > range
		if not bot.weapon or bot.weapon.Parent ~= target or not bot.onSince or isOut then
			local armed = closest(target, position, true)
			if hasArms and (not armed or (armed.spot - position).Magnitude > range) then
				armed = left
			end
			bot.weapon = if armed then armed.part else nil
		end
		at = left.spot
	else
		bot.weapon = nil
	end
	local way = at - position
	local speed = mech:GetAttribute("Speed")
	assert(typeof(speed) == "number", "Missing mech attribute Speed")
	if sees and isMelee and body then
		-- It cuts off the way of an enemy that moves.
		local lead = BotBrain.lead(distance, speed * Boost.SPEED, not Detour.needed(mech))
		at += body.AssemblyLinearVelocity * Vector3.new(1, 0, 1) * lead
	end
	-- Rock and wrecks can stand between it and its goal, so it goes from one free spot to the next. In a fight it faces its
	-- target. One in the air flies over all of it.
	local isFighting = bot.stays or (sees and distance <= range)
	local spot = if isFighting or MechDrive.isFlying(mech) then at else ArenaWays.toward(mech, position, at, now) or at
	local far = (spot - position).Magnitude
	local x, z = Aim.toward(spot.X - position.X, spot.Z - position.Z)
	local toward = if x and z then Vector3.new(x, 0, z) else root.CFrame.LookVector
	bot.facing = if x then toward else nil
	local ahead, aside = 1, 0
	if now < bot.backOutUntil then
		ahead, aside = -0.7, bot.side * 0.7
	elseif sees and now >= bot.aheadUntil then
		ahead, aside = BotBrain.walk(distance, range, bot.side, isMelee)
	end
	bot.direction = toward * ahead + Vector3.new(-toward.Z, 0, toward.X) * aside
	local isFreeing = now < bot.backOutUntil or now < bot.aheadUntil
	if sees and not isMelee and distance <= range and not isFreeing and Detour.needed(mech) then
		bot.gear = BotBrain.gear(distance, range, bot.gear)
		local along, across = BotBrain.weave(bot.side, bot.gear)
		local facing = toward * along + Vector3.new(-toward.Z, 0, toward.X) * across
		bot.direction, bot.facing = facing * bot.gear, facing
	elseif not isMelee then
		bot.gear = 1
	end
	local touches = isMelee and sees and target ~= nil and isAgainst(mech, target)
	local spentAt = mech:GetAttribute("EnergySpentAt")
	local sinceHit = if typeof(spentAt) == "number" then workspace:GetServerTimeNow() - spentAt else math.huge
	-- Where a melee bot wants to stand. One that slides along its enemy without hitting it is stuck.
	local isOn = touches and BotBrain.isHitting(isMelee, sinceHit)
	bot.onSince = if isOn then bot.onSince or now else nil
	local isChasing, isShort = false, false
	if isMelee then
		local steer, turnRate = mech:GetAttribute("Steer"), mech:GetAttribute("TurnRate")
		local isFree = sees and spot == at and Detour.needed(mech) and not isFreeing
		local going = if body then body.AssemblyLinearVelocity * Vector3.new(1, 0, 1) else Vector3.zero
		isChasing = isFree and going.Magnitude > speed * BotBrain.CHASES_FROM
		if isChasing and target then
			bot.gear = 1
			isShort = chase(mech, bot, root, target, way, speed, thrust)
		elseif isFree and not isOn and typeof(steer) == "string" and typeof(turnRate) == "number" then
			local forward = root.CFrame.LookVector
			local flat = Vector3.new(forward.X, 0, forward.Z)
			local off = if flat.Magnitude > 0.1 then math.acos(math.clamp(flat.Unit:Dot(toward), -1, 1)) else 0
			local flatFar = ((spot - position) * Vector3.new(1, 0, 1)).Magnitude
			-- The slowest way to turn as fast as it can takes the least room. Until it points at its enemy it drives like that.
			local easy = Steering.easy(steer)
			bot.gear = BotBrain.lineUp(flatFar, off, speed * easy / (turnRate * Steering.turn(steer, easy)), bot.gear)
			bot.direction *= bot.gear * (if bot.gear < 0 or math.cos(off) < AHEAD then easy else 1)
		else
			bot.gear = 1
		end
	end
	if not isChasing then
		bot.heading = nil
		table.clear(bot.courses)
	end
	-- One that cuts or punches its enemy is where it wants to be.
	if isOn or (position - bot.cagedFrom).Magnitude > CAGE then
		bot.cagedFrom, bot.cagedAt = position, now
	elseif sees and now - bot.cagedAt > CAGED_AFTER then
		bot.detour, bot.failed, bot.backOutUntil = nil, nil, 0
		bot.aheadUntil = now + LEAVE_FOR
		standsWell(bot, position, now)
	end
	local least = if sees then STUCK_STUDS else math.max(STUCK_STUDS, speed * STUCK_AFTER * SLIDING)
	if bot.stays then
		bot.direction = Vector3.zero
	elseif
		isOn
		or ((not touches or bot.gear < 0) and (position - bot.movedFrom).Magnitude > least)
		or isTurning(bot.detour, now)
	then
		bot.movedFrom, bot.movedAt = position, now
		if bot.onSince and now - bot.onSince > bot.skill.holds and now >= bot.backOutUntil then
			bot.backOutUntil, bot.onSince = now + BACK_OUT_FOR, nil
		end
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

	local isClosingIn = sees
		and isMelee
		and not bot.stays
		and not bot.detour
		and now >= bot.backOutUntil
		and bot.gear > 0
	local strafes = mech:GetAttribute("Steer") == "strafe"
	local gap = if left and strafes then (left.spot - position).Magnitude else distance
	local away = if body then body.AssemblyLinearVelocity:Dot(toward) / math.max(speed, 1) else 0
	local thrusts = thrust > LEAST_PUSH
	boost(
		mech,
		bot,
		if isChasing
			then isClosingIn and isShort and BotBrain.canBoost(bot.meter.left, bot.boosts, thrusts)
			else BotBrain.boosts(isClosingIn, gap, strafes, bot.meter.left, bot.boosts, away, thrusts)
	)

	if now < bot.waitUntil and not sees and not back then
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
		weapon = nil,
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
		onSince = nil,
		courses = {},
		heading = nil,
		turning = 0,
		boosts = false,
		meter = Boost.new(),
		detour = nil,
		failed = nil,
		stays = stays == true,
		returns = false,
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
		local sprints = Boost.step(bot.meter, seconds, bot.boosts, bot.direction.Magnitude > 0.1)
		local direction = if bot.rises then Vector3.zero else bot.direction
		MechDrive.step(mech, direction, seconds, bot.boosts, bot.facing, sprints, bot.jumping, bot.sinking)
		-- Players see the flames, as under a player's flyer.
		local lifting = MechDrive.isFlying(mech)
		if lifting ~= bot.lifting then
			bot.lifting = lifting
			mech:SetAttribute("Lifting", lifting or nil)
		end
	end
end)

return Bots
