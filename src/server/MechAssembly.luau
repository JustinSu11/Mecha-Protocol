--!strict
-- Turns a valid build into a mech in the world: one solid body that MechDrive can move.
local PhysicsService = game:GetService("PhysicsService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local BuildRules = require(Shared.BuildRules)
local MechLayout = require(Shared.MechLayout)
local MechStats = require(Shared.MechStats)
local Parts = require(Shared.Parts)

local MechAssembly = {}

-- Parts that broke off hit the ground but never trip a mech.
PhysicsService:RegisterCollisionGroup("Mechs")
PhysicsService:RegisterCollisionGroup("Wrecks")
PhysicsService:CollisionGroupSetCollidable("Mechs", "Wrecks", false)

-- Block colors for parts that have no model yet.
local COLORS: { [Parts.Kind]: Color3 } = {
	Cpu = Color3.fromRGB(230, 190, 60),
	Structure = Color3.fromRGB(130, 130, 135),
	Movement = Color3.fromRGB(70, 110, 170),
	Joint = Color3.fromRGB(170, 120, 70),
	Arm = Color3.fromRGB(150, 95, 60),
	Weapon = Color3.fromRGB(180, 60, 50),
	Utility = Color3.fromRGB(80, 150, 90),
}
-- Roblox mass for each unit of part weight.
local MASS = 200
local ROOT_SIZE = 16

local function toCFrame(spot: MechLayout.Spot): CFrame
	local p, r, u, b = spot.position, spot.right, spot.up, spot.back
	return CFrame.new(p.x, p.y, p.z, r.x, u.x, b.x, r.y, u.y, b.y, r.z, u.z, b.z)
end

local function weld(root: BasePart, part: BasePart)
	local joint = Instance.new("WeldConstraint")
	joint.Part0 = root
	joint.Part1 = part
	joint.Parent = part
end

-- The model is only a skin. The block from the part list is what gets hit.
local function addSkin(id: string, block: BasePart)
	local models = ReplicatedStorage:FindFirstChild("PartModels")
	local template = models and models:FindFirstChild(id)
	if not template or not template:IsA("Model") then
		return
	end
	local skin = template:Clone()
	skin.Name = "Skin"
	skin:PivotTo(block.CFrame)
	for _, item in skin:GetDescendants() do
		if item:IsA("BasePart") then
			item.Anchored = false
			item.Massless = true
			item.CanCollide = false
			item.CanTouch = false
			item.CanQuery = false
			-- Welded to the block, so it falls off with it.
			weld(block, item)
		end
	end
	skin.Parent = block
	block.Transparency = 1
end

-- The caller checks the build first. The CPU ends up `height` studs above `ground`, facing the same way.
-- Set the mech's Parent to put it in the world.
function MechAssembly.create(build: BuildRules.Build, ground: CFrame): Model
	local stats = MechStats.of(build)
	local mech = Instance.new("Model")
	mech.Name = "Mech"
	mech.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	mech:SetAttribute("Speed", stats.speed)
	mech:SetAttribute("Height", stats.height)

	-- All the weight sits in one hidden part, so a lopsided mech still drives straight.
	local root = Instance.new("Part")
	root.Name = "Root"
	root.Size = Vector3.one * ROOT_SIZE
	root.Transparency = 1
	root.CanCollide = false
	root.CanTouch = false
	root.CanQuery = false
	root.RootPriority = 127
	root.CustomPhysicalProperties =
		PhysicalProperties.new(math.clamp(stats.weight * MASS / ROOT_SIZE ^ 3, 0.01, 100), 0.3, 0)
	root.Parent = mech
	mech.PrimaryPart = root

	local center = Instance.new("Attachment")
	center.Parent = root
	local move = Instance.new("LinearVelocity")
	move.Name = "Move"
	move.Attachment0 = center
	move.RelativeTo = Enum.ActuatorRelativeTo.World
	move.ForceLimitMode = Enum.ForceLimitMode.PerAxis
	move.MaxAxesForce = Vector3.zero
	move.Parent = root
	local face = Instance.new("AlignOrientation")
	face.Name = "Face"
	face.Mode = Enum.OrientationAlignmentMode.OneAttachment
	face.Attachment0 = center
	face.MaxTorque = math.huge
	face.MaxAngularVelocity = math.max(stats.turnRate, 0.1)
	face.Responsiveness = 15
	face.CFrame = ground.Rotation
	face.Parent = root

	for index, spot in MechLayout.place(build) do
		local id = build[index].id
		local part = Parts.list[id]
		local block = Instance.new("Part")
		block.Name = id
		block.Size = Vector3.new(part.size[1], part.size[2], part.size[3])
		block.CFrame = toCFrame(spot)
		block.Color = COLORS[part.kind]
		block.Material = Enum.Material.Metal
		block.Massless = true
		block.CollisionGroup = "Mechs"
		block:SetAttribute("Index", index)
		block.Parent = mech
		weld(root, block)
		addSkin(id, block)
	end
	mech:PivotTo(ground * CFrame.new(0, stats.height + 2, 0))
	return mech
end

return MechAssembly
