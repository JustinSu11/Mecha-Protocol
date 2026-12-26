--!strict
-- Blades cut whatever enemy they touch, for as long as they touch it. What a charge does on top is in Collisions.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Ability = require(ReplicatedStorage.Shared.Ability)
local Energy = require(ReplicatedStorage.Shared.Energy)
local Parts = require(ReplicatedStorage.Shared.Parts)
local Passives = require(ReplicatedStorage.Shared.Passives)
local Reload = require(ReplicatedStorage.Shared.Reload)
local Saw = require(ReplicatedStorage.Shared.Saw)
local Contact = require(script.Parent.Contact)
local MechHealth = require(script.Parent.MechHealth)

local Blades = {}

-- A blade that touches nothing looks again after this many seconds.
local LOOK_AGAIN = 0.1

-- When a blade may cut next, and whether it cut the last time it was due, so that it is in contact now.
type Edge = { at: number, cuts: boolean }

-- The part of an enemy that a blade touches, the closest to its middle, and where.
local function touched(mech: Model, blade: BasePart): (Model?, number, Vector3)
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mech }
	local around = blade.Size + Vector3.one * 2 * Saw.REACH
	local enemies = MechHealth.enemiesOf(mech)
	local best: Model?, index, spot, nearest = nil, 0, Vector3.zero, math.huge
	local own = { { index = 0, frame = blade.CFrame, size = blade.Size } }
	for _, block in workspace:GetPartBoundsInBox(blade.CFrame, around, params) do
		local other = block.Parent
		-- Only what the blade can hurt: a squadmate in between doesn't stop it.
		if not other or not other:IsA("Model") or not table.find(enemies, other) then
			continue
		end
		for _, pair in Contact.pairs(own, MechHealth.boxes(block)) do
			local far = (pair.at - blade.Position).Magnitude
			if far < nearest then
				best, index, spot, nearest = other, pair.other.index, pair.at, far
			end
		end
	end
	return best, index, spot
end

-- Cuts once with every blade of this mech that is due, touches something and can pay for it.
local function cut(mech: Model, edges: { [BasePart]: Edge }, sparks: UnreliableRemoteEvent, now: number)
	local clock = workspace:GetServerTimeNow()
	local jammed = mech:GetAttribute("JammedUntil")
	if
		mech:GetAttribute("Armed") ~= true
		or not Ability.isOver(if typeof(jammed) == "number" then jammed else nil, clock)
	then
		return
	end
	for blade, edge in table.clone(edges) do
		local at = edge.at
		-- An earlier one may have ended the fight.
		if now < at or not mech.Parent then
			continue
		end
		edge.at = now + LOOK_AGAIN
		local energy = Energy.of(mech, clock)
		if energy < Saw.ENERGY then
			continue
		end
		local other, index, spot = touched(mech, blade)
		edge.cuts = false
		local damage = Parts.list[blade.Name].cut
		if not other or not damage then
			continue
		end
		local shove = { force = damage, light = true }
		if MechHealth.hitPart(other, index, damage, mech, "Blade", shove, nil, Saw.CARRIES) <= 0 then
			continue
		end
		edge.cuts = true
		-- Only blades that touch something share the cuts, so one that hangs in the air takes none from the others.
		local count = 0
		for _, each in edges do
			count += if each.cuts then 1 else 0
		end
		edge.at = Reload.next(at, now, Saw.every(count))
		mech:SetAttribute("EnergyLeft", energy - Saw.ENERGY)
		mech:SetAttribute("EnergySpentAt", clock)
		local passive = Passives.of(blade.Name)
		if passive and passive.name == "Shred" then
			MechHealth.shred(other, index)
		end
		sparks:FireAllClients(spot, damage, blade.Name)
	end
end

-- Call once for every mech that can fight. `sparks` tells every device where a blade cuts.
function Blades.add(mech: Model, sparks: UnreliableRemoteEvent)
	local edges: { [BasePart]: Edge } = {}
	local function watch(block: Instance)
		if block:IsA("BasePart") and Parts.jobs[block.Name] == "Blade" then
			edges[block] = { at = 0, cuts = false }
			-- A blade that broke off cuts nothing.
			block:GetPropertyChangedSignal("Parent"):Once(function()
				edges[block] = nil
			end)
		end
	end
	for _, block in mech:GetChildren() do
		watch(block)
	end
	-- Repairs can add blades later.
	local added = mech.ChildAdded:Connect(watch)
	local step = RunService.Heartbeat:Connect(function()
		if next(edges) then
			cut(mech, edges, sparks, os.clock())
		end
	end)
	mech.Destroying:Once(function()
		added:Disconnect()
		step:Disconnect()
	end)
end

return Blades
