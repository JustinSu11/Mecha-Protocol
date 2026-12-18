--!strict
-- Opens the ground above the player's own lift while it goes up, so they see the sky from the shaft. The ground is
-- only hidden on this player's device. Everyone else sees the lift come out of a black opening.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local LiftView = {}

-- The ground that the player's lift passes through now. The camera doesn't count it as a wall.
LiftView.ground = {} :: { [BasePart]: boolean }

-- Seconds between looks for ground that only now arrived on this device.
local TICK = 0.25
-- How deep below the lid to look for ground, in studs.
local DEEP = 230

local function show(hidden: number)
	for item in LiftView.ground do
		item.LocalTransparencyModifier = hidden
	end
end

local function clear()
	show(0)
	table.clear(LiftView.ground)
end

-- The raised floor of the lift this mech is in, while it is still on its way.
local function floorOf(yard: Instance, root: BasePart): (BasePart?, CFrame?)
	local lifts = yard:FindFirstChild("SpawnPoints")
	for _, lift in if lifts then lifts:GetChildren() else {} do
		local platform = lift:FindFirstChild("Platform")
		local home = platform and platform:GetAttribute("Home")
		if platform and platform:IsA("BasePart") and typeof(home) == "CFrame" then
			local offset = home:PointToObjectSpace(root.Position)
			if math.abs(offset.X) < platform.Size.X / 2 and math.abs(offset.Z) < platform.Size.Z / 2 then
				return platform, home
			end
		end
	end
	return nil, nil
end

local function collect(yard: Instance, platform: BasePart, home: CFrame)
	local inside: { Instance } = {}
	for _, name in { "Foundations", "Arena" } do
		local folder = yard:FindFirstChild(name)
		if folder then
			table.insert(inside, folder)
		end
	end
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = inside
	local size = Vector3.new(platform.Size.X, DEEP, platform.Size.Z)
	for _, item in workspace:GetPartBoundsInBox(home * CFrame.new(0, 10 - DEEP / 2, 0), size, params) do
		LiftView.ground[item] = true
	end
	local shade = platform.Parent and platform.Parent:FindFirstChild("Shade")
	if shade and shade:IsA("BasePart") then
		LiftView.ground[shade] = true
	end
end

function LiftView.start()
	local yard = assert(workspace:WaitForChild("SoloYard", math.huge))
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local own = tostring(Players.LocalPlayer.UserId)
	local nextLook = 0
	RunService.PreRender:Connect(function()
		local mech = if yard:GetAttribute("LiftState") == "Launching" then mechs:FindFirstChild(own) else nil
		local root = mech and mech:IsA("Model") and mech.PrimaryPart
		local camera = workspace.CurrentCamera
		local platform: BasePart?, home: CFrame? = nil, nil
		if root then
			platform, home = floorOf(yard, root)
		end
		if not platform or not home or not camera then
			if next(LiftView.ground) then
				clear()
			end
			return
		end
		if os.clock() >= nextLook then
			nextLook = os.clock() + TICK
			collect(yard, platform, home)
		end
		-- Once the camera is out, the ground has to be there again.
		show(if camera.CFrame.Position.Y < home.Y then 1 else 0)
	end)
end

return LiftView
