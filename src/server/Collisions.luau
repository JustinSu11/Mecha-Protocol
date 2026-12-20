--!strict
-- Damage when mechs hit each other: rams, blades, fists and kicks.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Achievements = require(ReplicatedStorage.Shared.Achievements)
local Damage = require(ReplicatedStorage.Shared.Damage)
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local Parts = require(ReplicatedStorage.Shared.Parts)
local Passives = require(ReplicatedStorage.Shared.Passives)
local Contact = require(script.Parent.Contact)
local MechHealth = require(script.Parent.MechHealth)

local Collisions = {}

type Motion = { position: Vector3, velocity: Vector3, spin: Vector3 }

-- The same two parts can only trade damage this often, in seconds.
local REPEAT_AFTER = 0.5
-- No part counts as moving faster than this, whatever a player's device reports.
local TOP_SPEED = 300

-- How each mech moved before the latest physics step. A hit has already slowed it down by the time Touched runs.
local before: { [Model]: Motion } = {}
local lastHit: { [BasePart]: { [BasePart]: number } } = {}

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
		end
	end
end)

-- How fast a mech was moving along `direction` at the point where it was hit. Far out on a spinning mech that is
-- faster than near its middle.
local function approach(mech: Model, at: Vector3, direction: Vector3): number
	local motion = before[mech]
	local velocity = motion.velocity + motion.spin:Cross(at - motion.position)
	return math.clamp(velocity:Dot(direction), -TOP_SPEED, TOP_SPEED)
end

-- The share of collision damage a mech takes.
local function shareTaken(mech: Model): number
	local root = mech.PrimaryPart
	local share = if MechHealth.hasPassive(mech, "Crumple zone") then Passives.CRUMPLE_SHARE else 1
	if root and MechHealth.hasPassive(mech, "Brace") then
		share *= Passives.brace(before[mech].velocity:Dot(root.CFrame.LookVector))
	end
	return share
end

-- The share of collision damage a mech deals.
local function shareDealt(mech: Model): number
	local share = if MechHealth.hasPassive(mech, "Crush") then Passives.CRUSH_SHARE else 1
	local own = mech:GetAttribute(if MechDrive.isSkating(mech) then "SkateSpeed" else "Speed")
	if typeof(own) == "number" and MechHealth.hasPassive(mech, "Ramjet") then
		local velocity = before[mech].velocity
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
	local part, otherPart = Parts.list[block.Name], Parts.list[other.Name]
	local line = other.Position - block.Position
	if not part or not otherPart or line.Magnitude < 0.01 then
		return
	end
	local now = os.clock()
	local hits, otherHits = lastHit[block], lastHit[other]
	if not hits or not otherHits or now - (hits[other] or 0) < REPEAT_AFTER then
		return
	end
	-- Touched runs once for each side, so both remember the hit.
	hits[other] = now
	otherHits[block] = now

	local toward = line.Unit
	local at = Contact.between(block.CFrame, block.Size, other.CFrame, other.Size)
	local damage, otherDamage = Damage.clash(
		part,
		otherPart,
		approach(mech, at, toward),
		approach(otherMech, at, -toward),
		shareDealt(mech),
		shareDealt(otherMech)
	)
	-- Both are worked out first, because a hit can destroy a mech.
	damage *= shareTaken(mech)
	otherDamage *= shareTaken(otherMech)
	local hardest = math.max(damage, otherDamage)
	if hardest > 0 then
		clashes:FireAllClients(at, hardest)
	end
	if damage > 0 then
		MechHealth.hit(block, damage, otherMech, meansOf(other))
		if shreds(other) then
			MechHealth.shred(block)
		end
	end
	if otherDamage > 0 then
		MechHealth.hit(other, otherDamage, mech, meansOf(block))
		if shreds(block) then
			MechHealth.shred(other)
		end
	end
end

-- Call once for every mech that can fight, after MechHealth.add.
function Collisions.add(mech: Model)
	before[mech] = { position = mech:GetPivot().Position, velocity = Vector3.zero, spin = Vector3.zero }
	mech.Destroying:Once(function()
		before[mech] = nil
	end)
	local function watch(block: Instance)
		if block:IsA("BasePart") and block:GetAttribute("Index") ~= nil then
			lastHit[block] = {}
			local touching = block.Touched:Connect(function(other)
				touched(mech, block, other)
			end)
			-- Broken parts leave the mech, and they can't hurt anyone.
			block:GetPropertyChangedSignal("Parent"):Once(function()
				touching:Disconnect()
				lastHit[block] = nil
			end)
		end
	end
	for _, block in mech:GetChildren() do
		watch(block)
	end
	-- Repairs can add parts later.
	mech.ChildAdded:Connect(watch)
end

return Collisions
