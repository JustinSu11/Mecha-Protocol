--!strict
-- Connects the damage rules to mechs in the world: parts fall off, the mech slows down, and it explodes.
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Achievements = require(ReplicatedStorage.Shared.Achievements)
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local Damage = require(ReplicatedStorage.Shared.Damage)
local Energy = require(ReplicatedStorage.Shared.Energy)
local FirstFight = require(ReplicatedStorage.Shared.FirstFight)
local MechStats = require(ReplicatedStorage.Shared.MechStats)
local Passives = require(ReplicatedStorage.Shared.Passives)
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local Recoil = require(ReplicatedStorage.Shared.Recoil)
local Repair = require(ReplicatedStorage.Shared.Repair)
local Shove = require(ReplicatedStorage.Shared.Shove)
local Fights = require(script.Parent.Fights)
local KillFeed = require(script.Parent.KillFeed)
local MechAssembly = require(script.Parent.MechAssembly)
local WreckNotice = require(script.Parent.WreckNotice)

local MechHealth = {}

-- What a mech's Practice attribute says in the hangar's shared yard.
MechHealth.YARD = "Yard"

type Entry = {
	state: Damage.State,
	blocks: { BasePart },
	exploded: () -> (),
	hitAt: number,
	cloakedAt: number?,
	-- When it last moved, for Dig in.
	movedAt: number,
	-- Until when each part takes more damage, because a blade shredded it.
	shreddedUntil: { [number]: number },
	-- Goes up with every new fight, so a shield that broke in the last one doesn't come back in this one.
	fight: number,
	-- Health of all its parts when none is hurt, for how hard a hit tips it.
	wholeHealth: number,
	-- The share of a bot's damage that it takes, if a player drives it.
	botShare: number,
	-- Whether how it moves is about to be worked out again.
	restating: boolean,
	-- Its parts from the outermost to the innermost, once something needed that.
	outer: { number }?,
}

-- Seconds that broken parts stay on the ground.
local WRECK_TIME = 6
-- A mech slower than this stands still, in studs per second, and how often to check, in seconds.
local STILL_SPEED = 3
local STILL_CHECK = 0.1
-- How often a refilling shield grows, in seconds. The bar on the HUD slides for as long, so it fills without jumps.
local REFILL_STEP = 0.25

-- What one blast did to a mech and still has to happen. Breaking parts off once, at the end, splits each shared block
-- once instead of once for each cube.
type Struck = {
	entry: Entry,
	damage: Damage.Blast,
	lost: { number },
	-- Whether a part broke since the screens were last told what is being rebuilt.
	stale: boolean,
	digs: boolean,
	cloaks: boolean,
}
export type Blast = { [Model]: Struck }

local entries: { [Model]: Entry } = {}

-- Tells a pilot's device that a hit pushed its mech, because the device moves it. Bots tip on the server.
local tips = Instance.new("RemoteEvent")
tips.Name = "Tips"
tips.Parent = ReplicatedStorage

-- Pushes the mech away from whoever hit it. `share` is how strong the hit is next to its whole health. The target of a new
-- player's first fight pushes nobody: on 2026-12-25 it knocked one over seconds after they had learned to walk.
local function push(mech: Model, target: BasePart, attacker: Model, share: number, light: boolean, owner: Player?)
	local from = attacker.PrimaryPart
	if not from or share <= 0 or attacker:GetAttribute("TargetOf") ~= nil then
		return
	end
	local way = (target.Position - from.Position) * Vector3.new(1, 0, 1)
	if way.Magnitude < 1e-3 then
		return
	end
	if owner then
		tips:FireClient(owner, way.Unit, share, light)
	else
		MechDrive.tip(mech, way.Unit, share, light)
	end
end

-- Whether what `attacker` does may change `victim`: its health, its shield, its weapons or how it stands. Both have to
-- be in the same practice arena, or both in a match. In the yard only practice targets can be hurt. The attribute `Target`
-- marks one that is everybody's, and `TargetOf` the target of one player's first fight.
function MechHealth.mayHurt(attacker: Model, victim: Model): boolean
	local place = victim:GetAttribute("Practice")
	if place ~= attacker:GetAttribute("Practice") or not FirstFight.mayTrade(attacker, victim) then
		return false
	end
	if place ~= MechHealth.YARD then
		return true
	end
	return victim:GetAttribute("Target") == true
		or victim:GetAttribute("TargetOf") ~= nil
		or attacker:GetAttribute("TargetOf") ~= nil
end

-- Every mech that can take damage right now.
function MechHealth.mechs(): { Model }
	local mechs = {}
	for mech in entries do
		table.insert(mechs, mech)
	end
	return mechs
end

-- The mechs that `mech` can damage.
function MechHealth.enemiesOf(mech: Model): { Model }
	local enemies = {}
	for other in entries do
		local squad = other:GetAttribute("Squad")
		local isEnemy = other ~= mech and (squad == nil or squad ~= mech:GetAttribute("Squad"))
		if isEnemy and MechHealth.mayHurt(mech, other) then
			table.insert(enemies, other)
		end
	end
	return enemies
end

-- Rounded up, so it only shows 0 once the shield is broken. What it can take when full goes along, because that drops
-- when the strongest shield part breaks off.
local function showShield(mech: Model, state: Damage.State)
	mech:SetAttribute("Shield", math.ceil(state.shield))
	mech:SetAttribute("ShieldFull", math.ceil(Damage.fullShield(state)))
end

-- Call once for every assembled mech that can be damaged. `exploded` runs after it is gone.
function MechHealth.add(mech: Model, build: BuildRules.Build, exploded: () -> ())
	local blocks: { BasePart } = {}
	for _, block in mech:GetChildren() do
		if block:IsA("BasePart") then
			for _, index in MechAssembly.partsOf(block) do
				blocks[index] = block
			end
		end
	end
	local state = Damage.new(build)
	entries[mech] = {
		state = state,
		blocks = blocks,
		exploded = exploded,
		hitAt = 0,
		cloakedAt = nil,
		movedAt = os.clock(),
		shreddedUntil = {},
		fight = 0,
		wholeHealth = Damage.wholeHealth(state),
		botShare = Damage.botShare(build),
		restating = false,
	}
	mech:SetAttribute("Power", state.power)
	mech:SetAttribute("PowerLeft", 1)
	mech:SetAttribute("Taken", 0)
	showShield(mech, state)
	mech.Destroying:Once(function()
		entries[mech] = nil
	end)
end

-- Call when a mech starts a match, or enters or leaves a practice arena.
function MechHealth.newFight(mech: Model)
	Energy.refill(mech)
	local entry = entries[mech]
	if entry then
		entry.fight += 1
		Damage.renewShield(entry.state)
		showShield(mech, entry.state)
	end
end

local function breakOff(block: BasePart)
	local joint = block:FindFirstChildOfClass("WeldConstraint")
	if joint then
		joint:Destroy()
	end
	MechAssembly.release(block)
	block.Massless = false
	block.CanQuery = false
	block.CollisionGroup = "Wrecks"
	block:SetAttribute("Index", nil)
	block.Parent = workspace
	Debris:AddItem(block, WRECK_TIME)
end

-- Runs `change`, which takes blocks off a mech or puts some on. Roblox forgets whose device moves a mech when a block is
-- welded onto it, and hands it to whoever is near, which can be the enemy (Studio, 2026-12-25). So it gets that back.
local function keepingOwner(mech: Model, change: () -> ())
	local root = mech.PrimaryPart
	local isOwned = root and root:CanSetNetworkOwnership() and not root:GetNetworkOwnershipAuto()
	local owner = if root and isOwned then root:GetNetworkOwner() else nil
	change()
	if root and isOwned then
		root:SetNetworkOwner(owner)
	end
end

-- Breaks parts off. A cube that shares its block with others gets one of its own first.
local function breakParts(mech: Model, entry: Entry, lost: { number })
	local shared: { [BasePart]: { number } } = {}
	for _, index in lost do
		local block = entry.blocks[index]
		if #MechAssembly.partsOf(block) > 1 then
			shared[block] = shared[block] or {}
			table.insert(shared[block], index)
		else
			breakOff(block)
		end
	end
	for block, out in shared do
		local loose, left = MechAssembly.split(mech, entry.state.build, block, out)
		for index, cube in loose do
			entry.blocks[index] = cube
			breakOff(cube)
		end
		for index, rest in left do
			entry.blocks[index] = rest
		end
	end
end

-- An exploding mech blows apart: every part it still had flies off and lies on the ground for a while, like a part
-- that broke off. `lost` are the parts that the lethal hit broke off a moment before: they already lie loose, with their
-- own time to go, and fly off with the rest. Cubes that share a block fly off as one chunk.
local function blowApart(mech: Model, entry: Entry, lost: { number })
	local root = mech.PrimaryPart
	local middle = mech:GetPivot().Position
	local carried = if root then root.AssemblyLinearVelocity else Vector3.zero
	local random = Random.new()
	local thrown: { [BasePart]: boolean } = {}
	for index, isAttached in Recoil.flying(entry.state.attached, lost) do
		local block = entry.blocks[index]
		if not block or not block.Parent or thrown[block] then
			continue
		end
		thrown[block] = true
		local from = block.Position - middle
		local x, y, z = Recoil.scatter(from.X, from.Z, random:NextNumber())
		if isAttached then
			breakOff(block)
		end
		-- The server throws it, so the throw shows the same on every screen.
		if block:CanSetNetworkOwnership() then
			block:SetNetworkOwner(nil)
		end
		block.AssemblyLinearVelocity = carried + Vector3.new(x, y, z)
		block.AssemblyAngularVelocity = random:NextUnitVector() * Recoil.SCATTER_SPIN * random:NextNumber()
	end
end

local function refresh(mech: Model, state: Damage.State)
	mech:SetAttribute("PowerLeft", Damage.powerLeft(state))
	-- For the squadmate who heals it. In whole percent, so that it isn't sent more often than anyone can see.
	local rebuilding = Repair.rebuilding(state)
	mech:SetAttribute("Rebuilding", if rebuilding then math.floor(rebuilding * 100) / 100 else nil)
end

-- Call when parts came off or back on, which changes how the mech moves. A blast breaks many parts in one moment, so
-- this waits until all of them are off and works it out once.
local function moveAgain(mech: Model, entry: Entry)
	if entry.restating then
		return
	end
	entry.restating = true
	task.defer(function()
		entry.restating = false
		if entries[mech] == entry then
			local state = entry.state
			MechAssembly.setStats(mech, MechStats.of(state.build, state.attached, state.spots))
		end
	end)
end

-- Whether a part with this passive is still on the mech.
function MechHealth.hasPassive(mech: Model, name: string): boolean
	local entry = entries[mech]
	return entry ~= nil and Passives.count(entry.state.build, name, entry.state.attached) > 0
end

-- Call when a part broke off. The players' devices hide the mech.
local function cloak(mech: Model, entry: Entry)
	local last, now = entry.cloakedAt, os.clock()
	if not MechHealth.hasPassive(mech, "Cloak") or not Passives.canCloak(last and now - last) then
		return
	end
	entry.cloakedAt = now
	mech:SetAttribute("Cloaked", true)
	task.delay(Passives.CLOAK_TIME, function()
		mech:SetAttribute("Cloaked", nil)
	end)
end

-- Call when the shield broke. With Second wind it comes back even under fire, if the mech still has a shield part by then.
local function awaitSecondWind(mech: Model, entry: Entry)
	local fight = entry.fight
	task.delay(Passives.SECOND_WIND_AFTER, function()
		if entries[mech] == entry and entry.fight == fight and Damage.restoreShield(entry.state) then
			showShield(mech, entry.state)
		end
	end)
end

-- Gives a mech up to `health` back, or all of it without a number. Returns how much that was.
function MechHealth.repair(mech: Model, health: number?): number
	local entry = entries[mech]
	if not entry then
		return 0
	end
	local state = entry.state
	local joined, restored = Repair.mend(state, health or math.huge)
	if #joined > 0 then
		keepingOwner(mech, function()
			MechAssembly.restore(mech, state.build, state.spots, entry.blocks, joined)
		end)
		moveAgain(mech, entry)
	end
	refresh(mech, state)
	return restored
end

-- A kill repairs the mech that made it completely, however small the destroyed one was. It waits until the shot is
-- through, because parts that come back would change the mech in the middle of it.
local function healForKill(killer: Model)
	task.defer(function()
		-- It may be gone itself by now, and nothing repairs outside the closing circle.
		if not entries[killer] or not killer.PrimaryPart or killer:GetAttribute("Outside") == true then
			return
		end
		local given = MechHealth.repair(killer)
		if given >= 1 then
			-- The pilot's device says so. The time tells it when to stop.
			killer:SetAttribute("KillHealed", math.floor(given))
			killer:SetAttribute("KillHealedAt", workspace:GetServerTimeNow())
		end
	end)
end

-- How much of its health a mech has left, from 0 to 1.
function MechHealth.condition(mech: Model): number
	local entry = entries[mech]
	return if entry then Repair.condition(entry.state) else 0
end

-- How much of its Power a mech has left, from 0 to 1. Nothing once it exploded.
function MechHealth.powerLeft(mech: Model): number
	local entry = entries[mech]
	return if entry then Damage.powerLeft(entry.state) else 0
end

-- A repair beam hit `target`. It gives health back to a squadmate's mech for free, and does nothing to anyone else.
-- Returns whether it gave any.
function MechHealth.mend(target: Instance, amount: number, healer: Model): boolean
	local mech = target.Parent
	local entry = if mech and mech:IsA("Model") then entries[mech] else nil
	if not mech or not mech:IsA("Model") or not entry or mech == healer or mech:GetAttribute("Armed") ~= true then
		return false
	end
	local squad = mech:GetAttribute("Squad")
	if squad == nil or squad ~= healer:GetAttribute("Squad") then
		return false
	end
	local place = mech:GetAttribute("Practice")
	-- In the yard nobody changes another player's mech, and that goes for repairs too.
	if place ~= healer:GetAttribute("Practice") or place == MechHealth.YARD then
		return false
	end
	-- Nothing repairs outside the closing circle.
	if mech:GetAttribute("Outside") == true then
		return false
	end
	local restored = MechHealth.repair(mech, amount)
	Fights.mended(healer, restored)
	return restored > 0
end

-- Whether the mech took damage after `time`, as given by os.clock.
function MechHealth.hitSince(mech: Model, time: number): boolean
	local entry = entries[mech]
	return entry ~= nil and entry.hitAt > time
end

-- Call after a blade with Shred hit a part. Another hit only starts the time again.
function MechHealth.shred(mech: Model, index: number)
	local entry = entries[mech]
	if entry then
		entry.shreddedUntil[index] = os.clock() + Passives.SHRED_TIME
	end
end

-- The parts of a living mech that this block stands for, each with the box it fills. Several cubes can share a block.
function MechHealth.boxes(block: BasePart): { { index: number, frame: CFrame, size: Vector3 } }
	local mech = block.Parent
	local entry = if mech and mech:IsA("Model") then entries[mech] else nil
	local boxes = {}
	for _, index in if entry then MechAssembly.partsOf(block) else {} do
		local frame, size = MechAssembly.boxOf((entry :: Entry).state.build, block, index)
		table.insert(boxes, { index = index, frame = frame, size = size })
	end
	return boxes
end

-- Does what a blast's hits left to do. Call it after the last one, before anything else can happen to the mechs.
function MechHealth.settle(blast: Blast)
	for mech, struck in blast do
		local entry = struck.entry
		showShield(mech, entry.state)
		if #struck.lost > 0 then
			keepingOwner(mech, function()
				breakParts(mech, entry, struck.lost)
			end)
			if struck.stale then
				refresh(mech, entry.state)
			end
			moveAgain(mech, entry)
		end
	end
	table.clear(blast)
end

-- What `hitPart` and `wear` share. Without an `attacker` nobody gets anything for it and nothing pushes.
local function damagePart(
	mech: Model,
	index: number,
	amount: number,
	attacker: Model?,
	means: Achievements.Means?,
	shove: Shove.Shove?,
	blast: Blast?,
	carries: number?
): (number, number)
	-- A stray shot from the arena can't hurt a mech in the hangar.
	if mech:GetAttribute("Armed") ~= true then
		return 0, 0
	end
	-- An admin turned on god mode for its pilot. A player's mech is named after their user ID.
	local pilot = tonumber(mech.Name)
	local owner = if pilot then Players:GetPlayerByUserId(pilot) else nil
	if owner and owner:GetAttribute("AdminGod") == true then
		return 0, 0
	end
	local entry = entries[mech]
	if not entry then
		return 0, 0
	end
	local state = entry.state
	-- An earlier hit of the same blast may have broken it off.
	if not state.attached[index] then
		return 0, 0
	end
	local target = entry.blocks[index]
	local pending: Blast = blast or {}
	local struck = pending[mech]
	if not struck then
		local damage: Damage.Blast = { whole = false }
		struck = {
			entry = entry,
			damage = damage,
			lost = {},
			stale = false,
			digs = true,
			cloaks = true,
		}
		pending[mech] = struck
	end
	-- Better parts protect a player from bots. A bot's mech isn't named after a user ID.
	local fromBot = if owner and attacker and not tonumber(attacker.Name) then entry.botShare else 1
	amount *= fromBot
	-- Looking through the whole build for a passive is slow, so it is only done again while there is one. Digging in and
	-- shredding are about weapons.
	if attacker and struck.digs then
		struck.digs = MechHealth.hasPassive(mech, "Dig in")
		if struck.digs then
			amount *= Passives.digIn(os.clock() - entry.movedAt)
		end
	end
	if attacker and os.clock() < (entry.shreddedUntil[index] or 0) then
		amount *= Passives.SHRED_SHARE
	end
	-- The target of a new player's first fight never destroys their mech. It repairs once the shot is through.
	if
		attacker
		and attacker:GetAttribute("TargetOf") ~= nil
		and Damage.isLethal(state, index, amount, carries or 0)
	then
		task.defer(MechHealth.repair, mech, nil)
		return 0, 0
	end
	local before = state.health[index]
	local result = Damage.carry(state, index, amount, carries or 0, struck.damage)
	-- What is being rebuilt is as it was at the last break: a later hit that breaks nothing doesn't change it.
	if struck.stale and #result.lost == 0 then
		local after = state.health[index]
		state.health[index] = before
		refresh(mech, state)
		state.health[index] = after
		struck.stale = false
	end
	if result.dealt > 0 then
		entry.hitAt = os.clock()
		-- The closing circle bites once a second and isn't a hit. The screen says so in its own way.
		if attacker then
			-- Counts the hits, so its pilot flinches in the rig. Looks only.
			local hits = mech:GetAttribute("Hits")
			mech:SetAttribute("Hits", (if typeof(hits) == "number" then hits else 0) + 1)
			-- What all hits took so far, as a share of its whole health, so its pilot's screen flashes by how big one was.
			local taken = mech:GetAttribute("Taken")
			local share = result.dealt / entry.wholeHealth
			mech:SetAttribute("Taken", (if typeof(taken) == "number" then taken else 0) + share)
		end
		if attacker and not result.exploded then
			local share = if shove then Shove.share(shove, entry.wholeHealth) else result.dealt / entry.wholeHealth
			push(mech, target, attacker, share, shove ~= nil and shove.light, owner)
		end
	end
	if result.shieldBroke and not result.exploded then
		awaitSecondWind(mech, entry)
	end
	-- Everybody's practice target pays nothing: no score, kill or anything that comes from them. Its pilot still sees what
	-- their guns do to it.
	if attacker and mech:GetAttribute("Target") == true then
		local practiced = attacker:GetAttribute("Practiced")
		attacker:SetAttribute("Practiced", (if typeof(practiced) == "number" then practiced else 0) + result.dealt)
	elseif attacker and means then
		local from = attacker.PrimaryPart
		Fights.record(
			attacker,
			mech,
			result.dealt,
			means,
			if result.exploded then state.power else nil,
			#result.lost,
			if from then (target.Position - from.Position).Magnitude else nil
		)
	end
	table.move(result.lost, 1, #result.lost, #struck.lost + 1, struck.lost)
	if result.exploded then
		-- What this blast broke, here and on other mechs, comes off before anything else happens.
		MechHealth.settle(pending)
		WreckNotice.send(owner, mech, attacker)
		if attacker then
			-- Everybody's practice target pays nothing, and that goes for health too.
			if mech:GetAttribute("Target") ~= true then
				healForKill(attacker)
			end
		end
		KillFeed.send(mech, attacker)
		entries[mech] = nil
		local explosion = Instance.new("Explosion")
		explosion.Position = mech:GetPivot().Position
		explosion.BlastRadius = 60
		-- For show only. Nearby mechs take no damage.
		explosion.BlastPressure = 0
		explosion.DestroyJointRadiusPercent = 0
		explosion.Parent = workspace
		blowApart(mech, entry, result.lost)
		mech:Destroy()
		-- It may wait, and the shot that did this still has work to do.
		task.spawn(entry.exploded)
	else
		if #result.lost > 0 then
			struck.stale = true
			-- Asked when the first part breaks, as the part with the passive can break off later in the same blast.
			if struck.cloaks then
				struck.cloaks = false
				cloak(mech, entry)
			end
		end
		if not blast then
			MechHealth.settle(pending)
		end
	end
	-- The shot itself lost as much as it would have without that share, so a railgun doesn't go on through a part that holds.
	return result.dealt / fromBot, result.soaked / fromBot
end

-- Damages the part that was hit at the spot `at`. The rest is like `hitPart`.
function MechHealth.hit(
	target: Instance,
	at: Vector3,
	amount: number,
	attacker: Model,
	means: Achievements.Means,
	shove: Shove.Shove?,
	carries: number?
): (number, number)
	local mech = target.Parent
	local entry = if mech and mech:IsA("Model") then entries[mech] else nil
	if not mech or not mech:IsA("Model") or not entry or not target:IsA("BasePart") then
		return 0, 0
	end
	local index = MechAssembly.partAt(entry.state.build, target, at)
	if not index then
		return 0, 0
	end
	return MechHealth.hitPart(mech, index, amount, attacker, means, shove, nil, carries)
end

-- Damages one part, and counts it for the attacker. Anything that isn't a part of a living mech is ignored.
-- `shove` is how hard it pushes the mech. Without one, as in a ram, it pushes as hard as what it dealt.
-- Returns what it dealt, and how much of that the shield took.
-- A blast that hits many parts passes the same `blast` for each, and calls `settle` after the last.
-- With `carries`, what is left when the part breaks goes on into up to that many parts joined to it.
function MechHealth.hitPart(
	mech: Model,
	index: number,
	amount: number,
	attacker: Model,
	means: Achievements.Means,
	shove: Shove.Shove?,
	blast: Blast?,
	carries: number?
): (number, number)
	if not MechHealth.mayHurt(attacker, mech) then
		return 0, 0
	end
	local squad = mech:GetAttribute("Squad")
	if squad ~= nil and squad == attacker:GetAttribute("Squad") then
		return 0, 0
	end
	return damagePart(mech, index, amount, attacker, means, shove, blast, carries)
end

-- The parts of a mech, the farthest from the middle of its build first.
local function outerParts(state: Damage.State): { number }
	local x, y, z = 0, 0, 0
	for _, spot in state.spots do
		x += spot.position.x / #state.spots
		y += spot.position.y / #state.spots
		z += spot.position.z / #state.spots
	end
	local function far(index: number): number
		local at = state.spots[index].position
		return (at.x - x) ^ 2 + (at.y - y) ^ 2 + (at.z - z) ^ 2
	end
	local parts: { number } = {}
	for index in state.build do
		table.insert(parts, index)
	end
	table.sort(parts, function(a: number, b: number): boolean
		return far(a) > far(b) or (far(a) == far(b) and a < b)
	end)
	return parts
end

-- Damage that nobody deals, such as from outside the closing circle. It takes `share` of the mech's whole health off
-- its outermost parts, one after the other, and gives nobody any score.
function MechHealth.wear(mech: Model, share: number)
	local entry = entries[mech]
	if not entry then
		return
	end
	local outer = entry.outer or outerParts(entry.state)
	entry.outer = outer
	local left = entry.wholeHealth * share
	local blast: Blast = {}
	for _, index in outer do
		-- An exploded mech is gone.
		if left <= 0 or entries[mech] ~= entry then
			break
		end
		if entry.state.attached[index] then
			left -= (damagePart(mech, index, left, nil, nil, nil, blast))
		end
	end
	MechHealth.settle(blast)
end

task.spawn(function()
	while true do
		for mech, entry in entries do
			local root = mech.PrimaryPart
			if root and root.AssemblyLinearVelocity.Magnitude > STILL_SPEED then
				entry.movedAt = os.clock()
			end
		end
		task.wait(STILL_CHECK)
	end
end)

task.spawn(function()
	while true do
		local passed = task.wait(REFILL_STEP)
		for mech, entry in entries do
			if Damage.refillShield(entry.state, os.clock() - entry.hitAt, passed) then
				showShield(mech, entry.state)
			end
		end
	end
end)

return MechHealth
