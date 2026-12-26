--!strict
-- Opens the ground above the player's own lift while it goes up, so they see the sky from the shaft. The server digs out
-- the terrain, so this is for parts that are buried there. They are only hidden on this player's device.
-- The walls around their own lift (src/server/BlastWalls.luau) turn see-through for them, or the camera would only show
-- the back of a wall.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Loading = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Loading"))

local LiftView = {}

-- The ground that the player's lift passes through now. The camera doesn't count it as a wall.
LiftView.ground = {} :: { [BasePart]: boolean }

-- The walls around the lift this player stands on. The camera doesn't count them as walls either.
LiftView.walls = nil :: Instance?

-- How see-through a player's own walls are.
local FAINT = 0.75
-- Seconds between looks for ground that only now arrived on this device.
local TICK = 0.25
-- How much deeper than the shaft to look for ground, in studs.
local DEEPER = 38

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
end

local function fade(walls: Instance?, modifier: number)
	for _, item in if walls then walls:GetDescendants() else {} do
		if item:IsA("BasePart") then
			item.LocalTransparencyModifier = modifier
		end
	end
end

function LiftView.start()
	local yard = assert(workspace:WaitForChild("SoloYard", math.huge))
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local player = Players.LocalPlayer
	local own = tostring(player.UserId)
	local nextLook = 0
	RunService.PreRender:Connect(function()
		local state = Loading.lift(player:GetAttribute("Lift"), yard:GetAttribute("LiftState"))
		-- The walls stay up for a moment after the lift has arrived.
		local mech = mechs:FindFirstChild(own)
		local root = mech and mech:IsA("Model") and mech.PrimaryPart
		local camera = workspace.CurrentCamera
		local platform: BasePart? = if root then floorOf(yard, root) else nil
		local walls = if platform and platform.Parent then platform.Parent:FindFirstChild("BlastWalls") else nil
		if walls ~= LiftView.walls then
			fade(LiftView.walls, 0)
			LiftView.walls = walls
		end
		fade(walls, FAINT)
		if not platform or not camera or (state ~= "Loading" and state ~= "Launching") then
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
