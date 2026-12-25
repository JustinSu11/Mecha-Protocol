--!strict
-- Damage when mechs hit each other: rams, blades, fists and kicks.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Achievements = require(ReplicatedStorage.Shared.Achievements)
local Damage = require(ReplicatedStorage.Shared.Damage)
local FirstFight = require(ReplicatedStorage.Shared.FirstFight)
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local Pace = require(ReplicatedStorage.Shared.Pace)
local Parts = require(ReplicatedStorage.Shared.Parts)
local Passives = require(ReplicatedStorage.Shared.Passives)
local Blades = require(script.Parent.Blades)
local Contact = require(script.Parent.Contact)
local MechHealth = require(script.Parent.MechHealth)
local RamSpeed = require(script.Parent.RamSpeed)

local Collisions = {}

type Motion = { position: Vector3, velocity: Vector3, spin: Vector3 }

-- The same two parts can only trade damage this often, in seconds.
local REPEAT_AFTER = 0.5
-- No part counts as moving faster than this, whatever a player's device reports.
local TOP_SPEED = 300
-- Driving counts for less than it is, because mechs drive `Pace` times faster than the damage of a hit was tuned for.
-- They fall and spin as fast as they always did.
local DRIVING = Vector3.new(1 / Pace, 1, 1 / Pace)

-- How each mech moved before the latest physics step. A hit has already slowed it down by the time Touched runs.
local before: { [Model]: Motion } = {}
-- By the two mechs and the places of the two parts in their builds, because a cube's block changes when others break.
local lastHit: { [Model]: { [Model]: { [string]: number } } } = {}

-- Tells every device where two parts hurt each other and how hard, for the sparks. One that gets lost doesn't matter.
local clashes = Instance.new("UnreliableRemoteEvent")
clashes.Name = "Clashes"
clashes.Parent = ReplicatedStorage

RunService.PreSimulation:Connect(function()
	for mech in before do
		local root = mech.PrimaryPart
		if root then
			before[mech] = {
				position = root.Position,
				velocity = root.AssemblyLinearVelocity,
				spin = root.AssemblyAngularVelocity,
			}
			RamSpeed.record(mech, root.CFrame, os.clock())
		end
	end
end)

-- How a mech moved before the hit, no faster than the server saw it.
local function motionOf(mech: Model): Motion
	local motion = before[mech]
	local velocity, spin = RamSpeed.limit(mech, motion.velocity, motion.spin)
	return { position = motion.position, velocity = velocity, spin = spin }
end

-- How fast a mech was moving along `direction` at the point where it was hit, as the damage counts it. Far out on a
-- spinning mech that is faster than near its middle.
local function approach(motion: Motion, at: Vector3, direction: Vector3): number
	local velocity = motion.velocity * DRIVING + motion.spin:Cross(at - motion.position)
	return math.clamp(velocity:Dot(direction), -TOP_SPEED, TOP_SPEED)
end

-- The share of collision damage a mech takes.
local function shareTaken(mech: Model, motion: Motion): number
	local root = mech.PrimaryPart
	local share = if MechHealth.hasPassive(mech, "Crumple zone") then Passives.CRUMPLE_SHARE else 1
	if root and MechHealth.hasPassive(mech, "Brace") then
		share *= Passives.brace(motion.velocity:Dot(root.CFrame.LookVector))
	end
	return share
end

-- The share of collision damage a mech deals.
local function shareDealt(mech: Model, motion: Motion): number
	local share = if MechHealth.hasPassive(mech, "Crush") then Passives.CRUSH_SHARE else 1
	local own = mech:GetAttribute(if MechDrive.isSkating(mech) then "SkateSpeed" else "Speed")
	if typeof(own) == "number" and MechHealth.hasPassive(mech, "Ramjet") then
		local air = mech:GetAttribute("AirSpeed")
		local root = mech.PrimaryPart
		-- Off the ground, its rotors or wings are what carry it.
		if typeof(air) == "number" and air > 0 and root and not MechDrive.grounded(mech, root) then
			own = air
		end
		local velocity = motion.velocity
		share *= Passives.ramjet(Vector3.new(velocity.X, 0, velocity.Z).Magnitude, own)
	end
	return share
end

local function meansOf(striker: BasePart): Achievements.Means
	return if Parts.jobs[striker.Name] == "Blade" then "Blade" else "Ram"
end

local function shreds(striker: BasePart): boolean
	local passive = Passives.of(striker.Name)
	return passive ~= nil and passive.name == "Shred"
end

type Clash = { mech: Model, index: number, damage: number, by: Model, with: BasePart }

-- Whether these two parts traded damage a moment ago.
local function justTraded(mech: Model, index: number, otherMech: Model, otherIndex: number, now: number): boolean
	local hits = lastHit[mech]
	local on = hits and hits[otherMech]
	return on ~= nil and now - (on[`{index} {otherIndex}`] or 0) < REPEAT_AFTER
end

-- Whether these two parts haven't traded damage a moment ago. Touched runs once for each side, so both remember it.
local function isNew(mech: Model, index: number, otherMech: Model, otherIndex: number, now: number): boolean
	local hits, otherHits = lastHit[mech], lastHit[otherMech]
	if not hits or not otherHits then
		return false
	end
	local on, otherOn = hits[otherMech] or {}, otherHits[mech] or {}
	hits[otherMech], otherHits[mech] = on, otherOn
	if justTraded(mech, index, otherMech, otherIndex, now) then
		return false
	end
	on[`{index} {otherIndex}`], otherOn[`{otherIndex} {index}`] = now, now
	return true
end

local function touched(mech: Model, block: BasePart, other: BasePart)
	local otherMech = other.Parent
	if not otherMech or not otherMech:IsA("Model") or otherMech == mech then
		return
	end
	if not before[otherMech] or not before[mech] then
		return
	end
	-- Weapons and rams only work where the server has armed both mechs, and never between squadmates.
	local squad = mech:GetAttribute("Squad")
	if mech:GetAttribute("Armed") ~= true or otherMech:GetAttribute("Armed") ~= true then
		return
	end
	if squad ~= nil and squad == otherMech:GetAttribute("Squad") then
		return
	end
	-- No sparks and no shred either between someone and another player's first target.
	if not FirstFight.mayTrade(mech, otherMech) then
		return
	end
	local part, otherPart = Parts.list[block.Name], Parts.list[other.Name]
	if not part or not otherPart then
		return
	end
	-- Both sides are worked out for every two parts that touch before any gets damaged, because a hit can destroy a mech.
	local hits: { Clash } = {}
	local hardest, spot = 0, block.Position
	local now = os.clock()
	local motion, otherMotion = motionOf(mech), motionOf(otherMech)
	-- Mechs that grind touch many times a second, so what just traded is dropped before it is worked out.
	local found = Contact.pairs(MechHealth.boxes(block), MechHealth.boxes(other), function(index, otherIndex)
		return justTraded(mech, index, otherMech, otherIndex, now)
	end)
	for _, pair in found do
		local line = pair.other.frame.Position - pair.one.frame.Position
		if line.Magnitude < 0.01 or not isNew(mech, pair.one.index, otherMech, pair.other.index, now) then
			continue
		end
		local toward = line.Unit
		local damage, otherDamage = Damage.clash(
			part,
			otherPart,
			approach(motion, pair.at, toward),
			approach(otherMotion, pair.at, -toward),
			shareDealt(mech, motion),
			shareDealt(otherMech, otherMotion)
		)
		damage *= shareTaken(mech, motion)
		otherDamage *= shareTaken(otherMech, otherMotion)
		if math.max(damage, otherDamage) > hardest then
			hardest, spot = math.max(damage, otherDamage), pair.at
		end
		table.insert(hits, { mech = mech, index = pair.one.index, damage = damage, by = otherMech, with = other })
		table.insert(
			hits,
			{ mech = otherMech, index = pair.other.index, damage = otherDamage, by = mech, with = block }
		)
	end
	if hardest > 0 then
		-- A blade cuts, and anything else crashes. Every device plays another sound for it.
		local isCut = if Parts.jobs[block.Name] == "Blade"
			then block
			elseif Parts.jobs[other.Name] == "Blade" then other
			else nil
		clashes:FireAllClients(spot, hardest, if isCut then isCut.Name else nil)
	end
	for _, hit in hits do
		if hit.damage > 0 then
			MechHealth.hitPart(hit.mech, hit.index, hit.damage, hit.by, meansOf(hit.with))
			if shreds(hit.with) and MechHealth.mayHurt(hit.by, hit.mech) then
				MechHealth.shred(hit.mech, hit.index)
			end
		end
	end
end

-- Call once for every mech that can fight, after MechHealth.add.
function Collisions.add(mech: Model)
	before[mech] = { position = mech:GetPivot().Position, velocity = Vector3.zero, spin = Vector3.zero }
	lastHit[mech] = {}
	mech.Destroying:Once(function()
		before[mech], lastHit[mech] = nil, nil
		RamSpeed.forget(mech)
		for _, hits in lastHit do
			hits[mech] = nil
		end
	end)
	local function watch(block: Instance)
		if block:IsA("BasePart") and block:GetAttribute("Index") ~= nil then
			local touching = block.Touched:Connect(function(other)
				touched(mech, block, other)
			end)
			-- Broken parts leave the mech, and they can't hurt anyone.
			block:GetPropertyChangedSignal("Parent"):Once(function()
				touching:Disconnect()
			end)
		end
	end
	for _, block in mech:GetChildren() do
		watch(block)
	end
	-- Repairs can add parts later.
	mech.ChildAdded:Connect(watch)
	Blades.add(mech, clashes)
end

return Collisions
