--!strict
-- Moves the models of legs and wheels on this player's device. The solid blocks that get hit stay put.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Gait = require(Shared:WaitForChild("Gait"))
local Parts = require(Shared:WaitForChild("Parts"))
local CameraShake = require(script.Parent:WaitForChild("CameraShake"))
local Nearby = require(script.Parent:WaitForChild("Nearby"))

local Walk = {}

-- Slower than this counts as standing still, in studs per second.
local STILL = 0.5
-- A mech that rises or falls faster than this is in the air, in studs per second.
local AIRBORNE = 40
local LEGS: { [string]: boolean } = { Leg = true, SpiderLeg = true }
local WHEELS: { [string]: boolean } = { Wheel = true }

local walked: { [Model]: number } = {}
-- Mechs whose legs are already at rest. Moving a joint costs physics time, so they are left alone.
local resting: { [Model]: boolean } = {}

-- How long a block is along a direction in its own space.
local function extent(block: BasePart, axis: Vector3): number
	local size = block.Size
	return math.abs(axis.X) * size.X + math.abs(axis.Y) * size.Y + math.abs(axis.Z) * size.Z
end

local function animate(mech: Model, root: BasePart, seconds: number)
	local velocity = root.AssemblyLinearVelocity
	local speed = Vector3.new(velocity.X, 0, velocity.Z).Magnitude
	if speed < STILL then
		if resting[mech] then
			return
		end
		speed = 0
	end
	resting[mech] = speed == 0 or nil
	local before = walked[mech] or 0
	local distance = before + speed * seconds
	walked[mech] = distance
	local order = 0
	local longest = 0
	for _, block in mech:GetChildren() do
		local job = Parts.jobs[block.Name]
		local isLeg = LEGS[job] == true
		if not job or not block:IsA("BasePart") or not (isLeg or WHEELS[job]) then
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
			longest = math.max(longest, length)
			local hip = up * length / 2
			local turn = CFrame.fromAxisAngle(right, Gait.legAngle(distance, speed, length, order))
			joint.C0 = CFrame.new(hip) * turn * CFrame.new(-hip)
		else
			-- Negative turns the top of the wheel forward.
			joint.C0 = CFrame.fromAxisAngle(right, -Gait.wheelAngle(distance, length))
		end
	end
	-- The mech is being carried while its root is anchored, such as on a lift.
	local grounded = math.abs(velocity.Y) < AIRBORNE and not root.Anchored
	if longest > 0 and grounded and Gait.footfalls(before, distance, longest) > 0 then
		local height = mech:GetAttribute("Height")
		CameraShake.footfall(root.Position - Vector3.yAxis * (if typeof(height) == "number" then height else 0))
	end
end

function Walk.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	mechs.ChildRemoved:Connect(function(mech)
		if mech:IsA("Model") then
			walked[mech] = nil
			resting[mech] = nil
		end
	end)
	CameraShake.start()
	Nearby.animate(animate)
end

return Walk
