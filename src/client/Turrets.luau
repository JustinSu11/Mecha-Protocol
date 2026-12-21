--!strict
-- Turns gun models toward what they aim at, on this player's device. The solid blocks that get hit stay put.
-- A gun that fires kicks back along its barrel with its muzzle tipping up, and springs back while it turns. A heavy
-- shot also rocks its mech's body back.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Barrel = require(Shared:WaitForChild("Barrel"))
local Parts = require(Shared:WaitForChild("Parts"))
local Recoil = require(Shared:WaitForChild("Recoil"))
local Reload = require(Shared:WaitForChild("Reload"))
local CameraShake = require(script.Parent:WaitForChild("CameraShake"))
local Nearby = require(script.Parent:WaitForChild("Nearby"))
local Trigger = require(script.Parent:WaitForChild("Trigger"))
local Walk = require(script.Parent:WaitForChild("Walk"))

local Turrets = {}

-- Higher turns faster.
local TURN_RATE = 12
-- A punch at something closer than this, in studs, only makes the fist jump back.
local CLOSE = 6
local PISTON_WIDTH = 5

-- The rod behind each fist that is out, by the fist's block.
local pistons: { [BasePart]: Part } = {}
-- The fists that a punch moved and that aren't back in their place yet.
local away: { [BasePart]: true } = {}
-- The fists that clean up after themselves already.
local watched: { [BasePart]: true } = {}
-- Closer to its place than this, in studs, a fist counts as back.
local BACK = 0.01

-- The rotary guns whose barrels are turning. `speed` is a share of the full speed, and `shotAt` is their last shot.
-- `turnedAt` is when they were last turned here, which is long ago for a mech that was far away.
type Rotor = { speed: number, shotAt: number, turnedAt: number, leaving: RBXScriptConnection }
local rotors: { [BasePart]: Rotor } = {}
-- Full speed, in radians a second.
local ROTOR_SPEED = 22
-- A gun that shot this recently, in seconds, is still firing. Its slowest shots are 0.19 seconds apart.
local STILL_FIRING = 0.4

-- When each drone's model last changed its size, so that it grows back at the same speed on every device.
local grownAt: { [BasePart]: number } = {}
setmetatable(grownAt, { __mode = "k" })

-- Makes the model of a drone as small as the parts around it need. Its muzzle and the effect on it shrink with it. Both
-- sizes are kept on the model: a table with weak keys forgets a model that is still there, and it would shrink again.
local function shrink(block: BasePart, now: number)
	local skin = block:FindFirstChild("Skin")
	if not skin or not skin:IsA("Model") then
		return
	end
	local mark = skin:GetAttribute("Shrunk")
	local shown = if typeof(mark) == "number" then mark else 1
	local seconds = now - (grownAt[block] or now)
	grownAt[block] = now
	local size = Barrel.grow(shown, Barrel.size(block, now), seconds)
	if size == shown then
		return
	end
	local known = skin:GetAttribute("FullScale")
	local full = if typeof(known) == "number" then known else skin:GetScale()
	skin:SetAttribute("FullScale", full)
	skin:SetAttribute("Shrunk", if size < 1 then size else nil)
	skin:ScaleTo(full * size)
end

-- Draws a rod from where the fist sits to where its model is now.
local function stretch(block: BasePart, joint: Weld)
	local piston = pistons[block]
	local out = joint.C0.Position
	local length = out.Magnitude
	if length < 1 or out:Dot(joint.C0.LookVector) < 0 then
		if piston then
			piston:Destroy()
			pistons[block] = nil
		end
		return
	end
	if not piston then
		local made = Instance.new("Part")
		made.Name = "Piston"
		made.Material = Enum.Material.Metal
		made.Color = Color3.fromRGB(120, 120, 125)
		made.Massless = true
		made.CanCollide = false
		made.CanTouch = false
		made.CanQuery = false
		local hold = Instance.new("Weld")
		hold.Name = "Hold"
		-- The model hangs on the mech's body, which bounces with its steps, so the rod does too.
		hold.Part0 = joint.Part0 or block
		hold.Part1 = made
		hold.Parent = made
		made.Parent = block
		pistons[block] = made
		made.Destroying:Once(function()
			if pistons[block] == made then
				pistons[block] = nil
			end
		end)
		piston = made
	end
	piston.Size = Vector3.new(PISTON_WIDTH, PISTON_WIDTH, length)
	local hold = piston:FindFirstChild("Hold")
	if hold and hold:IsA("Weld") then
		hold.C0 = CFrame.lookAlong(out / 2, out, joint.C0.UpVector)
	end
end

-- A blend of 1 gets there at once. `lunge` is how far the model jumps forward, in studs. Later turns pull it back.
local function turn(block: BasePart, target: Vector3?, blend: number, lunge: number?)
	local joint = block:FindFirstChild("SkinJoint")
	if not joint or not joint:IsA("Weld") then
		return
	end
	-- With nothing to aim at, it rests pointing straight ahead. A drone never hangs still in the air.
	local ahead = block.CFrame * Vector3.new(0, 0, -100)
	local facing = Barrel.facing(block, target or ahead)
	local now = os.clock()
	local part = Parts.list[block.Name]
	if part and part.gap then
		shrink(block, now)
	end
	local goal = facing + Barrel.adrift(block, now, facing)
	-- Moving a joint costs physics time, so a gun that already points the right way is left alone.
	if not joint.C0:FuzzyEq(goal, 0.001) then
		local at = joint.C0:Lerp(goal, blend)
		joint.C0 = if part and part.gap then Barrel.cleared(block, now, at) else at
	end
	if lunge then
		away[block] = true
		if not watched[block] then
			watched[block] = true
			block.Destroying:Once(function()
				away[block], watched[block] = nil, nil
			end)
		end
		joint.C0 *= CFrame.new(0, 0, if lunge < CLOSE then CLOSE else -lunge)
	elseif joint.C0.Position.Magnitude < BACK or joint.C0:FuzzyEq(goal, BACK) then
		away[block] = nil
	end
	if Barrel.isPunch(block) then
		stretch(block, joint)
	end
end

-- Kicks a gun's model back along its barrel after it fired `way`, a direction in the world. Later turns pull it back,
-- the same way they pull back a fist.
local function kick(block: BasePart, way: Vector3)
	local part = Parts.list[block.Name]
	local joint = block:FindFirstChild("SkinJoint")
	if not part or not part.gun or not joint or not joint:IsA("Weld") then
		return
	end
	local back, climb = Recoil.kick(part.gun, block.Size.Z)
	if back <= 0 then
		return
	end
	away[block] = true
	if not watched[block] then
		watched[block] = true
		block.Destroying:Once(function()
			away[block], watched[block] = nil, nil
		end)
	end
	joint.C0 *= CFrame.new(0, 0, back) * CFrame.Angles(climb, 0, 0)
	local mech = block.Parent
	if mech and mech:IsA("Model") and way.Magnitude > 0 then
		Walk.rock(mech, -way.Unit, Recoil.shotDamage(part.gun), Recoil.FIRE_ROCK)
	end
end

local function startRotor(block: BasePart)
	local rotor = rotors[block]
	if rotor then
		-- They slowed down while the gun was silent, also if nobody saw it.
		local now = os.clock()
		if now - rotor.shotAt > STILL_FIRING then
			rotor.speed = Reload.turning(rotor.speed, now - rotor.turnedAt, now - rotor.shotAt, STILL_FIRING)
			rotor.turnedAt = now
		end
		rotor.shotAt = now
	elseif block:FindFirstChild("Rotor") then
		local leaving = block.Destroying:Once(function()
			rotors[block] = nil
		end)
		rotors[block] = { speed = 0, shotAt = os.clock(), turnedAt = os.clock(), leaving = leaving }
	end
end

-- The barrels turn around the line the gun points along, not around their own middle.
local function turnRotor(block: BasePart, rotor: Rotor)
	local now = os.clock()
	local seconds = now - rotor.turnedAt
	rotor.turnedAt = now
	rotor.speed = Reload.turning(rotor.speed, seconds, now - rotor.shotAt, STILL_FIRING)
	if rotor.speed == 0 then
		rotor.leaving:Disconnect()
		rotors[block] = nil
		return
	end
	local link = block:FindFirstChild("Rotor")
	local hold = if link and link:IsA("ObjectValue") then link.Value else nil
	if hold and hold:IsA("Weld") then
		hold.C0 = CFrame.Angles(0, 0, -rotor.speed * ROTOR_SPEED * seconds) * hold.C0
	end
end

function Turrets.start()
	local own = tostring(Players.LocalPlayer.UserId)
	CameraShake.start()
	Nearby.animate(function(mech, _, seconds)
		local armed = mech:GetAttribute("Armed") == true
		-- A fist that had just punched when the fight ended has to come back first, and barrels have to stop.
		if not armed and next(away) == nil and next(rotors) == nil then
			return
		end
		local blend = 1 - math.exp(-TURN_RATE * seconds)
		-- Other players' aim is only known from their shots.
		local shot = mech:GetAttribute("AimAt")
		local target = if not armed
			then nil
			elseif mech.Name == own then Trigger.aimPoint(mech)
			elseif typeof(shot) == "Vector3" then shot
			else nil
		for _, block in mech:GetChildren() do
			local part = Parts.list[block.Name]
			if part and part.gun and block:IsA("BasePart") then
				local aims = target and Barrel.muzzle(mech, block, target)
				turn(block, if aims then target else nil, blend)
				local rotor = rotors[block]
				if rotor then
					turnRotor(block, rotor)
				end
				if armed and block:GetAttribute("Charging") == true then
					CameraShake.rumble(block.Position)
				end
			end
		end
	end)
	-- A shot can arrive before the gun has turned, so this puts the barrel where the shot came from.
	local shown = assert(ReplicatedStorage:WaitForChild("Shots", math.huge))
	if shown:IsA("UnreliableRemoteEvent") then
		shown.OnClientEvent:Connect(function(shots: { Barrel.Shot })
			-- The pellets of each scattergun, which turns once and not toward every one of them.
			local pellets: { [BasePart]: { Vector3 } } = {}
			for _, shot in shots do
				local gun = shot.gun
				if not gun then
					continue
				end
				local path = shot.to - shot.from
				local part = Parts.list[gun.Name]
				if part and part.gun and part.gun.pellets then
					if path.Magnitude > 0 then
						local ways = pellets[gun] or {}
						pellets[gun] = ways
						table.insert(ways, path.Unit)
					end
				else
					local isPunch = Barrel.isPunch(gun)
					turn(gun, shot.to, 1, if isPunch then path.Magnitude else nil)
					if not isPunch then
						kick(gun, path)
					end
				end
				startRotor(gun)
			end
			for gun, ways in pellets do
				local mech, part = gun.Parent, Parts.list[gun.Name]
				local aimAt = mech and mech:GetAttribute("AimAt")
				local spread = part.gun and part.gun.spread or 0
				local target = if typeof(aimAt) == "Vector3" then aimAt else nil
				local middle = Barrel.middle(gun.Position, ways, spread, target)
				turn(gun, middle, 1)
				kick(gun, middle - gun.Position)
			end
		end)
	end
end

return Turrets
