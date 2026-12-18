--!strict
-- Moves an assembled mech as one object. It runs wherever the mech is simulated: on its pilot's device,
-- or on the server for mechs without a pilot.
local MechDrive = {}

-- Studs between the feet and the ground, so they don't drag.
local CLEARANCE = 1
-- How far below its feet a mech still finds the ground, so it follows slopes instead of hopping.
local REACH = 6
local ACCELERATION = 80
local LIFT_SPEED = 60

local function number(mech: Model, name: string): number
	local value = mech:GetAttribute(name)
	assert(typeof(value) == "number", `Missing mech attribute {name}`)
	return value
end

-- Call once per physics step. `direction` is where to go, flat and at most 1 long.
function MechDrive.step(mech: Model, direction: Vector3)
	local root = mech.PrimaryPart
	local move = root and root:FindFirstChild("Move")
	local face = root and root:FindFirstChild("Face")
	if not root or not move or not move:IsA("LinearVelocity") or not face or not face:IsA("AlignOrientation") then
		return
	end

	local height = number(mech, "Height") + CLEARANCE
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mech }
	params.RespectCanCollide = true
	params.CollisionGroup = "Mechs"
	local ground = workspace:Raycast(root.Position, Vector3.yAxis * -(height + REACH), params)

	local velocity = direction * number(mech, "Speed")
	local push = root.AssemblyMass * ACCELERATION
	if ground then
		local lift = math.clamp((height - ground.Distance) * 8, -LIFT_SPEED, LIFT_SPEED)
		move.VectorVelocity = Vector3.new(velocity.X, lift, velocity.Z)
		move.MaxAxesForce = Vector3.new(push, root.AssemblyMass * 2000, push)
	else
		-- In the air: no grip, so gravity takes over.
		move.MaxAxesForce = Vector3.zero
	end
	if direction.Magnitude > 0.1 then
		face.CFrame = CFrame.lookAlong(Vector3.zero, direction)
	end
end

return MechDrive
