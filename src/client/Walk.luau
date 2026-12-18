--!strict
-- Moves the models of legs and wheels on this player's device. The solid blocks that get hit stay put.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Gait = require(Shared:WaitForChild("Gait"))

local Walk = {}

-- Mechs further away than this don't animate, to save phones the work.
local FARTHEST = 1500
local LEGS: { [string]: boolean } = { JunkLeg = true, JunkSpiderLeg = true }
local WHEELS: { [string]: boolean } = { JunkWheel = true }

local walked: { [Model]: number } = {}

-- How long a block is along a direction in its own space.
local function extent(block: BasePart, axis: Vector3): number
	local size = block.Size
	return math.abs(axis.X) * size.X + math.abs(axis.Y) * size.Y + math.abs(axis.Z) * size.Z
end

local function animate(mech: Model, root: BasePart, seconds: number)
	local velocity = root.AssemblyLinearVelocity
	local speed = Vector3.new(velocity.X, 0, velocity.Z).Magnitude
	local distance = (walked[mech] or 0) + speed * seconds
	walked[mech] = distance
	local order = 0
	for _, block in mech:GetChildren() do
		local isLeg = LEGS[block.Name] == true
		if not block:IsA("BasePart") or not (isLeg or WHEELS[block.Name]) then
			continue
		end
		if isLeg then
			order += 1
		end
		local joint = block:FindFirstChild("SkinJoint")
		if not joint or not joint:IsA("Weld") then
			continue
		end
		local right = block.CFrame:VectorToObjectSpace(root.CFrame.RightVector)
		local up = block.CFrame:VectorToObjectSpace(root.CFrame.UpVector)
		local length = extent(block, up)
		if isLeg then
			local hip = up * length / 2
			local turn = CFrame.fromAxisAngle(right, Gait.legAngle(distance, speed, length, order))
			joint.C0 = CFrame.new(hip) * turn * CFrame.new(-hip)
		else
			-- Negative turns the top of the wheel forward.
			joint.C0 = CFrame.fromAxisAngle(right, -Gait.wheelAngle(distance, length))
		end
	end
end

function Walk.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	mechs.ChildRemoved:Connect(function(mech)
		if mech:IsA("Model") then
			walked[mech] = nil
		end
	end)
	RunService.PreRender:Connect(function(seconds)
		local camera = workspace.CurrentCamera
		for _, mech in mechs:GetChildren() do
			local root = mech:IsA("Model") and mech.PrimaryPart
			if camera and mech:IsA("Model") and root then
				if (root.Position - camera.CFrame.Position).Magnitude < FARTHEST then
					animate(mech, root, seconds)
				end
			end
		end
	end)
end

return Walk
