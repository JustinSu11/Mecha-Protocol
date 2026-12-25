--!strict
-- For a local copy only, a LocalScript in StarterPlayerScripts. A spider mech jumped on the spot for 14 seconds at a rock ledge
-- with no key pressed. When the own mech goes up or down fast without a key, this prints 120 frames of what its legs do:
-- lines with BOUNCE. Set workspace.BounceNow to true on the client to print the next 120 frames in any case.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local KEYS =
	{ Enum.KeyCode.W, Enum.KeyCode.A, Enum.KeyCode.S, Enum.KeyCode.D, Enum.KeyCode.Space, Enum.KeyCode.LeftControl }
local FRAMES, PAUSE, FAST = 120, 6, 25
local lines: { string } = {}
local left, readyAt, fastFor = 0, 0, 0
local start = os.clock()

local function round(value: number): number
	return math.round(value * 10) / 10
end
-- The same look for the ground as MechDrive's groundBelow, for legs: the highest thing under the feet.
local function under(mech: Model, root: BasePart, depth: number): (number?, string)
	local low, high = mech:GetAttribute("FeetLow"), mech:GetAttribute("FeetHigh")
	local height = mech:GetAttribute("Height")
	if typeof(low) ~= "Vector3" or typeof(high) ~= "Vector3" or type(height) ~= "number" then
		return nil, "no feet"
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mech }
	params.RespectCanCollide = true
	params.CollisionGroup = "Mechs"
	local look = root.CFrame.LookVector * Vector3.new(1, 0, 1)
	local middle = (low + high) / 2
	local from = CFrame.new(root.Position + Vector3.yAxis * (15 - height - 1))
		* CFrame.lookAlong(Vector3.zero, look)
		* CFrame.new(middle.X, 0, middle.Z)
	local hit = workspace:Blockcast(
		from,
		Vector3.new(high.X - low.X + 12, 1, high.Z - low.Z + 12),
		Vector3.yAxis * -depth,
		params
	)
	return if hit then hit.Position.Y else nil, if hit then `{hit.Instance.Name} {hit.Material.Name}` else "nothing"
end

RunService.PostSimulation:Connect(function(seconds: number)
	local mechs = workspace:FindFirstChild("Mechs")
	local mech = mechs and mechs:FindFirstChild(tostring(Players.LocalPlayer.UserId))
	local root = mech and mech:IsA("Model") and mech.PrimaryPart
	local move = root and root:FindFirstChild("Move")
	if not (mech and mech:IsA("Model") and root and move and move:IsA("LinearVelocity")) then
		return
	end
	local speed = root.AssemblyLinearVelocity
	local isPressed = false
	for _, key in KEYS do
		isPressed = isPressed or UserInputService:IsKeyDown(key)
	end
	fastFor = if not isPressed and math.abs(speed.Y) > FAST then fastFor + seconds else math.max(fastFor - seconds, 0)
	local now = os.clock()
	if left == 0 and now > readyAt and (fastFor > 0.3 or workspace:GetAttribute("BounceNow")) then
		workspace:SetAttribute("BounceNow", nil)
		left = FRAMES
		print(
			`BOUNCE start at {tostring(root.Position)}, steer {tostring(mech:GetAttribute("Steer"))}`,
			`height {tostring(mech:GetAttribute("Height"))}, feet {tostring(mech:GetAttribute("FeetLow"))} to {tostring(
				mech:GetAttribute("FeetHigh")
			)}`,
			`body {tostring(mech:GetAttribute("BodyLow"))} to {tostring(mech:GetAttribute("BodyHigh"))}, mass {round(
				root.AssemblyMass
			)}`
		)
	end
	if left == 0 then
		return
	end
	left -= 1
	local feet = root.Position.Y - (mech:GetAttribute("Height") :: number)
	local near, what = under(mech, root, 21)
	local deep, deepWhat = under(mech, root, 300)
	local _, tilt = root.CFrame:ToOrientation()
	table.insert(
		lines,
		`BOUNCE {round(now - start)} feet {round(feet)} up {round(speed.Y)} side {round(
			(speed * Vector3.new(1, 0, 1)).Magnitude
		)}`
			.. ` wants {round(move.VectorVelocity.Y)} force {round(move.MaxAxesForce.Y / root.AssemblyMass)}`
			.. ` ground {if near then round(near) else "none"} {what}, deeper {if deep then round(deep) else "none"} {deepWhat}`
			.. ` lean {round(math.deg(math.acos(math.clamp(root.CFrame.UpVector.Y, -1, 1))))} turn {round(
				math.deg(tilt)
			)}`
	)
	if left == 0 then
		for _, line in lines do
			print(line)
		end
		lines = {}
		readyAt = now + PAUSE
	end
end)
print("BOUNCE ready")
