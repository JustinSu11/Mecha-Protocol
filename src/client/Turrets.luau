--!strict
-- Turns gun models toward what they aim at, on this player's device. The solid blocks that get hit stay put.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Barrel = require(Shared:WaitForChild("Barrel"))
local Parts = require(Shared:WaitForChild("Parts"))
local Trigger = require(script.Parent:WaitForChild("Trigger"))

local Turrets = {}

-- Mechs further away than this don't animate, to save phones the work.
local FARTHEST = 1500
-- Higher turns faster.
local TURN_RATE = 12

-- A blend of 1 gets there at once.
local function turn(block: BasePart, target: Vector3?, blend: number)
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
	joint.C0 = joint.C0:Lerp(goal, blend)
end

function Turrets.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local own = tostring(Players.LocalPlayer.UserId)
	RunService.PreRender:Connect(function(seconds)
		local camera = workspace.CurrentCamera
		local blend = 1 - math.exp(-TURN_RATE * seconds)
		for _, mech in mechs:GetChildren() do
			if not camera or not mech:IsA("Model") or mech:GetAttribute("Armed") ~= true then
				continue
			end
			if (mech:GetPivot().Position - camera.CFrame.Position).Magnitude > FARTHEST then
				continue
			end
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
		end
	end)
	-- A shot can arrive before the gun has turned, so this puts the barrel where the shot came from.
	local shown = assert(ReplicatedStorage:WaitForChild("Shots", math.huge))
	if shown:IsA("UnreliableRemoteEvent") then
		shown.OnClientEvent:Connect(function(shots: { Barrel.Shot })
			for _, shot in shots do
				if shot.gun then
					turn(shot.gun, shot.to, 1)
				end
			end
		end)
	end
end

return Turrets
