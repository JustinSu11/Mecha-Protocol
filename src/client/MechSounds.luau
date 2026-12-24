--!strict
-- What the mechs around the camera sound like while they move, repair and lose or regain a shield. Guns, hits and steps
-- are played where their effects are shown. A cloak hides a mech's sounds from other players, as it hides its dust.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local GameSound = require(Shared:WaitForChild("GameSound"))
local MechDrive = require(Shared:WaitForChild("MechDrive"))
local Parts = require(Shared:WaitForChild("Parts"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local Nearby = require(script.Parent:WaitForChild("Nearby"))
local Walk = require(script.Parent:WaitForChild("Walk"))
local WorkingParts = require(script.Parent:WaitForChild("WorkingParts"))

local MechSounds = {}

-- A mech that leaves the ground faster than this, in studs per second, jumped. A slower one walked off an edge.
local JUMPS = 12
-- How loud hover pads, rotors and wings are while the mech floats on the spot. They reach full volume at full speed.
local HUM = 0.6

-- What a mech has, counted again when it gains or loses a part.
type Has = {
	blocks: { BasePart },
	wheels: boolean,
	tracks: boolean,
	pads: boolean,
	thrusters: boolean,
	launchers: { BasePart },
}
-- What it did one picture ago. `fall` is the fastest it fell since it left the ground, in studs per second.
type Before = { has: Has, at: Vector3, thrusts: boolean, stands: boolean, fall: number, charges: { [BasePart]: true } }
local befores: { [Model]: Before } = {}
local watched: { [Model]: { RBXScriptConnection } } = {}

local function count(blocks: { BasePart }): Has
	local has: Has =
		{ blocks = blocks, wheels = false, tracks = false, pads = false, thrusters = false, launchers = {} }
	for _, block in blocks do
		local job, part = Parts.jobs[block.Name], Parts.list[block.Name]
		has.wheels = has.wheels or job == "Wheel"
		has.tracks = has.tracks or job == "Track"
		has.pads = has.pads or part.hover ~= nil or part.lifts ~= nil
		has.thrusters = has.thrusters or part.thrust ~= nil
		if part.gun and part.gun.charge then
			table.insert(has.launchers, block)
		end
	end
	return has
end

local function isHidden(mech: Instance): boolean
	return mech:GetAttribute("Cloaked") == true and mech.Name ~= tostring(Players.LocalPlayer.UserId)
end

-- Whether its thrusters push it along or lift it.
local function fires(mech: Instance): boolean
	return mech:GetAttribute("Thrusting") == true or mech:GetAttribute("Lifting") == true
end

local function move(mech: Model, root: BasePart, before: Before)
	local has, at, velocity = before.has, root.Position, root.AssemblyLinearVelocity
	-- On a lift, the mech is carried.
	local isCarried = root.Anchored
	local thrusts = fires(mech) and has.thrusters and not isCarried
	if thrusts then
		if not before.thrusts then
			GameSounds.play("ThrustStart", at)
		end
		GameSounds.keep("Thrust", mech, at)
	end
	before.thrusts = thrusts

	local stands = isCarried or Walk.stands(mech)
	if stands and not before.stands then
		local share = GameSound.land(before.fall)
		if share > 0 then
			GameSounds.play("Land", at, share)
		end
	elseif before.stands and not stands and velocity.Y > JUMPS and not thrusts and not mech:GetAttribute("Lifting") then
		GameSounds.play("Jump", at)
	end
	before.fall = if stands then 0 else math.max(before.fall, -velocity.Y)
	before.stands = stands
	if isCarried then
		return
	end

	local speed = Vector3.new(velocity.X, 0, velocity.Z).Magnitude
	local roll = GameSound.roll(speed)
	if has.pads then
		GameSounds.keep("Hover", mech, at, HUM + (1 - HUM) * roll)
	end
	if stands and roll > 0 then
		if has.wheels then
			GameSounds.keep("Wheels", mech, at, roll)
		end
		if has.tracks then
			GameSounds.keep("Tracks", mech, at, roll)
		end
		if MechDrive.isSkating(mech) then
			GameSounds.keep("Skate", mech, at, roll)
		end
	end
end

-- A launcher that locks on is heard until its missile leaves.
local function lock(before: Before)
	for _, block in before.has.launchers do
		local charges = block:GetAttribute("Charging") == true
		if charges and not before.charges[block] then
			GameSounds.play("MissileLock", block.Position)
		end
		before.charges[block] = if charges then true else nil
	end
end

local function hear(mech: Model, root: BasePart)
	local blocks, before = WorkingParts.of(mech), befores[mech]
	if not before then
		before = { has = count(blocks), at = root.Position, thrusts = false, stands = true, fall = 0, charges = {} }
		befores[mech] = before
	elseif before.has.blocks ~= blocks then
		before.has = count(blocks)
	end
	before.at = root.Position
	if isHidden(mech) then
		-- It isn't heard landing or lighting its thrusters at the moment its cloak ends.
		before.thrusts, before.stands, before.fall = fires(mech), true, 0
		return
	end
	move(mech, root, before)
	lock(before)
	if mech:GetAttribute("Repairing") == true then
		GameSounds.keep("Repair", mech, root.Position)
	end
end

local function number(mech: Instance, name: string): number?
	local value = mech:GetAttribute(name)
	return if typeof(value) == "number" then value else nil
end

local function watch(mech: Instance)
	if not mech:IsA("Model") then
		return
	end
	local isOwn = mech.Name == tostring(Players.LocalPlayer.UserId)
	local shield, scrap = number(mech, "Shield"), number(mech, "Scrap")
	local connections = {}
	watched[mech] = connections
	table.insert(
		connections,
		mech:GetAttributeChangedSignal("Shield"):Connect(function()
			local was, now, root = shield, number(mech, "Shield"), mech.PrimaryPart
			shield = now
			if
				not was
				or not now
				or not root
				or not mech.Parent
				or isHidden(mech)
				or mech:GetAttribute("Armed") ~= true
			then
				return
			end
			if was > 0 and now <= 0 then
				local mirror = mech:FindFirstChild(GameSound.MIRROR) and GameSounds.play("MirrorBreak", root.Position)
				if not mirror then
					GameSounds.play("ShieldBreak", root.Position)
				end
			elseif was <= 0 and now > 0 then
				GameSounds.play("ShieldUp", root.Position)
			end
		end)
	)
	table.insert(
		connections,
		mech:GetAttributeChangedSignal("Piloted"):Connect(function()
			local root = mech.PrimaryPart
			if root and mech:GetAttribute("Piloted") == true then
				GameSounds.play("PlugIn", root.Position)
			end
		end)
	)
	if isOwn then
		table.insert(
			connections,
			mech:GetAttributeChangedSignal("Scrap"):Connect(function()
				local was, now = scrap, number(mech, "Scrap")
				scrap = now
				-- Repairs only take Scrap away.
				if was and now and now > was then
					GameSounds.play("Scrap")
				end
			end)
		)
	end
end

local function forget(mech: Model)
	for _, connection in watched[mech] or {} do
		connection:Disconnect()
	end
	-- The server swaps a mech for a new one when its pilot unplugs. One that comes home from a match or exploded is silent.
	local before = befores[mech]
	local fought = mech:GetAttribute("InMatch") == true or mech:GetAttribute("Armed") == true
	if before and mech:GetAttribute("Piloted") == true and not fought then
		GameSounds.play("Unplug", before.at)
	end
	watched[mech], befores[mech] = nil, nil
end

function MechSounds.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	mechs.ChildAdded:Connect(watch)
	mechs.ChildRemoved:Connect(function(mech)
		if mech:IsA("Model") then
			forget(mech)
		end
	end)
	for _, mech in mechs:GetChildren() do
		watch(mech)
	end
	Nearby.animate(hear)
end

return MechSounds
