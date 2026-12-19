--!strict
-- Drives mechs without a pilot: they walk up to the nearest enemy, circle it and shoot. A bot goes through the same
-- weapons, damage and movement as a player's mech, and only its aim and reactions make it easier or harder.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Aim = require(ReplicatedStorage.Shared.Aim)
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local Parts = require(ReplicatedStorage.Shared.Parts)
local BotBrain = require(script.Parent.BotBrain)
local Fire = require(script.Parent.Remotes.Fire)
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
	-- The part it shoots at, how far off its aim is, and when it picks both again.
	aimPart: BasePart?,
	aimOff: Vector3,
	aimAgainAt: number,
	direction: Vector3,
	facing: Vector3?,
	side: number,
	-- Where it last got anywhere, and until when it backs out of a dead end.
	movedFrom: Vector3,
	movedAt: number,
	backOutUntil: number,
}

-- Seconds between decisions, the same as a player holding the trigger.
local THINK_EVERY = 0.1
local AIM_AGAIN_AFTER = 0.7
-- A bot that moves less than this many studs in this many seconds is stuck.
local STUCK_STUDS, STUCK_AFTER = 8, 2
local BACK_OUT_FOR = 1.5
-- How close a mech without guns gets, so its blades touch.
local TOUCHING = 10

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
			table.insert(parts, block)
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
	if not bot.firing then
		bot.firing = true
		bot.press += 1
	end
	Fire.show(Weapons.fire(mech, part.Position + bot.aimOff, bot.press))
end

local function think(mech: Model, bot: Bot, now: number)
	local root = mech.PrimaryPart
	if not root then
		return
	end
	local position = root.Position
	local distances: { [Model]: number } = {}
	for _, other in bot.targets() do
		if other ~= mech and other.PrimaryPart then
			distances[other] = (other.PrimaryPart.Position - position).Magnitude
		end
	end
	local target = BotBrain.pick(distances, bot.target)
	if target ~= bot.target then
		bot.target, bot.seenAt = target, nil
	end
	local goal = target and target.PrimaryPart
	if not target or not goal then
		bot.direction, bot.facing = Vector3.zero, nil
		bot.movedFrom, bot.movedAt = position, now
		holdFire(mech, bot)
		return
	end

	local distance = distances[target]
	local sees = canSee(mech, position, target, goal.Position)
	bot.seenAt = if sees then bot.seenAt or now else nil

	local x, z = Aim.toward(goal.Position.X - position.X, goal.Position.Z - position.Z)
	local toward = if x and z then Vector3.new(x, 0, z) else root.CFrame.LookVector
	bot.facing = if x then toward else nil
	local ahead, aside = 1, 0
	if now < bot.backOutUntil then
		ahead, aside = -0.7, bot.side * 0.7
	elseif sees then
		ahead, aside = BotBrain.walk(distance, rangeOf(mech), bot.side)
	end
	bot.direction = toward * ahead + Vector3.new(-toward.Z, 0, toward.X) * aside
	if (position - bot.movedFrom).Magnitude > STUCK_STUDS then
		bot.movedFrom, bot.movedAt = position, now
	elseif now - bot.movedAt > STUCK_AFTER then
		bot.side = -bot.side
		bot.backOutUntil = now + BACK_OUT_FOR
		bot.movedFrom, bot.movedAt = position, now
	end

	if bot.seenAt and now - bot.seenAt >= bot.skill.reaction then
		shoot(mech, bot, target, distance, now)
	else
		holdFire(mech, bot)
	end
end

-- Starts driving a mech that is in the world. `targets` returns the mechs it may fight, and it can be in there itself.
function Bots.add(mech: Model, skill: BotBrain.Skill, targets: () -> { Model })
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
		aimPart = nil,
		aimOff = Vector3.zero,
		aimAgainAt = 0,
		direction = Vector3.zero,
		facing = nil,
		side = if random:NextNumber() < 0.5 then 1 else -1,
		movedFrom = root.Position,
		movedAt = os.clock(),
		backOutUntil = 0,
	}
	mech.Destroying:Once(function()
		bots[mech] = nil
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
		MechDrive.step(mech, bot.direction, seconds, false, bot.facing)
	end
end)

return Bots
