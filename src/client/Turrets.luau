--!strict
-- Turns gun models toward what they aim at, on this player's device. The solid blocks that get hit stay put.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Barrel = require(Shared:WaitForChild("Barrel"))
local Parts = require(Shared:WaitForChild("Parts"))
local Nearby = require(script.Parent:WaitForChild("Nearby"))
local Trigger = require(script.Parent:WaitForChild("Trigger"))

local Turrets = {}

-- Higher turns faster.
local TURN_RATE = 12

-- A blend of 1 gets there at once. `lunge` is how far the model jumps forward, in studs. Later turns pull it back.
local function turn(block: BasePart, target: Vector3?, blend: number, lunge: number?)
	local joint = block:FindFirstChild("SkinJoint")
	if not joint or not joint:IsA("Weld") then
		return
	end
	-- With nothing to aim at, it rests pointing straight ahead.
	local goal = CFrame.identity
	if target then
		local toward = block.CFrame:PointToObjectSpace(target)
		local up = if math.abs(toward.Unit.Y) > 0.99 then Vector3.xAxis else Vector3.yAxis
		goal = CFrame.lookAlong(Vector3.zero, toward, up)
	end
	-- Moving a joint costs physics time, so a gun that already points the right way is left alone.
	if not joint.C0:FuzzyEq(goal, 0.001) then
		joint.C0 = joint.C0:Lerp(goal, blend)
	end
	if lunge then
		joint.C0 *= CFrame.new(0, 0, -lunge)
	end
end

function Turrets.start()
	local own = tostring(Players.LocalPlayer.UserId)
	Nearby.animate(function(mech, _, seconds)
		if mech:GetAttribute("Armed") ~= true then
			return
		end
		local blend = 1 - math.exp(-TURN_RATE * seconds)
		-- Other players' aim is only known from their shots.
		local shot = mech:GetAttribute("AimAt")
		local target = if mech.Name == own
			then Trigger.aimPoint(mech)
			elseif typeof(shot) == "Vector3" then shot
			else nil
		for _, block in mech:GetChildren() do
			local part = Parts.list[block.Name]
			if part and part.gun and block:IsA("BasePart") then
				local aims = target and Barrel.muzzle(mech, block, target)
				turn(block, if aims then target else nil, blend)
			end
		end
	end)
	-- A shot can arrive before the gun has turned, so this puts the barrel where the shot came from.
	local shown = assert(ReplicatedStorage:WaitForChild("Shots", math.huge))
	if shown:IsA("UnreliableRemoteEvent") then
		shown.OnClientEvent:Connect(function(shots: { Barrel.Shot })
			for _, shot in shots do
				if shot.gun then
					local reach = (shot.to - shot.from).Magnitude
					turn(shot.gun, shot.to, 1, if Barrel.isPunch(shot.gun) then reach else nil)
				end
			end
		end)
	end
end

return Turrets
