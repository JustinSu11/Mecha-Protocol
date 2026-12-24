--!strict
-- Opens the ground above the player's own lift while it goes up, so they see the sky from the shaft. The ground is
-- only hidden on this player's device. Everyone else sees the lift come out of a black opening. When the player's mech
-- sinks into the floor of the hangar's yard, the floor stays in sight, but it doesn't stop the camera.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local LiftView = {}

-- The ground that the player's lift passes through now. The camera doesn't count it as a wall.
LiftView.ground = {} :: { [BasePart]: boolean }

-- Seconds between looks for ground that only now arrived on this device.
local TICK = 0.25
-- How much deeper than the shaft to look for ground, in studs.
local DEEPER = 38
-- What the camera goes through under a mech that sinks into the yard: the names are from models/map/giant_yard.luau.
local YARD_FLOOR = { YardFloor = true, YardRoad = true, BasementCeiling = true }
-- How far around the mech the camera can be then, in studs.
local AROUND = 1500

local function show(hidden: number)
	for item in LiftView.ground do
		item.LocalTransparencyModifier = hidden
	end
end

local function clear()
	show(0)
	table.clear(LiftView.ground)
end

-- Where the floor of a lift is once it is up.
local function homeOf(platform: BasePart): CFrame
	local home = platform:GetAttribute("Home")
	return if typeof(home) == "CFrame" then home else platform.CFrame
end

-- The floor of the lift this mech is in, or nothing while it is still in the airlock.
local function floorOf(yard: Instance, root: BasePart): BasePart?
	local lifts = yard:FindFirstChild("SpawnPoints")
	for _, lift in if lifts then lifts:GetChildren() else {} do
		local platform = lift:FindFirstChild("Platform")
		if platform and platform:IsA("BasePart") then
			local offset = homeOf(platform):PointToObjectSpace(root.Position)
			if math.abs(offset.X) < platform.Size.X / 2 and math.abs(offset.Z) < platform.Size.Z / 2 then
				return platform
			end
		end
	end
	return nil
end

local function collect(yard: Instance, platform: BasePart)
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
	local shaft = yard:GetAttribute("LiftDepth")
	local deep = (if type(shaft) == "number" then shaft else 0) + DEEPER
	local size = Vector3.new(platform.Size.X, deep, platform.Size.Z)
	local frame = homeOf(platform) * CFrame.new(0, 10 - deep / 2, 0)
	for _, item in workspace:GetPartBoundsInBox(frame, size, params) do
		LiftView.ground[item] = true
	end
	local shade = platform.Parent and platform.Parent:FindFirstChild("Shade")
	if shade and shade:IsA("BasePart") then
		LiftView.ground[shade] = true
	end
end

-- Whether this mech sinks into the yard, or is about to. It isn't on its lift yet.
local function isInYard(yard: Instance, mech: Instance, root: BasePart): boolean
	local ring, middle = yard:FindFirstChild("HangarRing"), yard:GetAttribute("HangarMiddle")
	local radius = ring and ring:GetAttribute("YardRadius")
	if mech:GetAttribute("InMatch") ~= true or typeof(radius) ~= "number" or typeof(middle) ~= "Vector3" then
		return false
	end
	return ((root.Position - middle) * Vector3.new(1, 0, 1)).Magnitude < radius
end

local function collectYard(yard: Instance, root: BasePart)
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { assert(yard:FindFirstChild("HangarRing")) }
	local middle = yard:GetAttribute("HangarMiddle") :: Vector3
	local at = Vector3.new(root.Position.X, middle.Y, root.Position.Z)
	for _, item in workspace:GetPartBoundsInBox(CFrame.new(at), Vector3.new(2 * AROUND, 30, 2 * AROUND), params) do
		if YARD_FLOOR[item.Name] then
			LiftView.ground[item] = true
		end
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
		local platform: BasePart? = if root then floorOf(yard, root) else nil
		if mech and root and not platform and isInYard(yard, mech, root) then
			if os.clock() >= nextLook then
				nextLook = os.clock() + TICK
				collectYard(yard, root)
			end
			return
		end
		if not platform or not camera then
			if next(LiftView.ground) then
				clear()
			end
			return
		end
		if os.clock() >= nextLook then
			nextLook = os.clock() + TICK
			collect(yard, platform)
		end
		-- Once the camera is out, the ground has to be there again.
		show(if camera.CFrame.Position.Y < homeOf(platform).Y then 1 else 0)
	end)
end

return LiftView
