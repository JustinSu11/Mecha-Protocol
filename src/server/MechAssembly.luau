--!strict
-- Turns a valid build into a mech in the world: one solid body that MechDrive can move.
local PhysicsService = game:GetService("PhysicsService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Aim = require(Shared.Aim)
local BuildRules = require(Shared.BuildRules)
local MechLayout = require(Shared.MechLayout)
local MechStats = require(Shared.MechStats)
local PartBlock = require(Shared.PartBlock)

local MechAssembly = {}

-- Parts that broke off hit the ground but never trip a mech.
PhysicsService:RegisterCollisionGroup("Mechs")
PhysicsService:RegisterCollisionGroup("Wrecks")
PhysicsService:CollisionGroupSetCollidable("Mechs", "Wrecks", false)

-- Roblox mass for each unit of part weight.
local MASS = 200
local ROOT_SIZE = 16

local function toVector(v: MechLayout.Vec): Vector3
	return Vector3.new(v.x, v.y, v.z)
end

-- Tells MechDrive how this mech moves. Call it again whenever the mech loses parts.
function MechAssembly.setStats(mech: Model, stats: MechStats.Stats)
	mech:SetAttribute("Speed", stats.speed)
	mech:SetAttribute("Climb", stats.climb)
	mech:SetAttribute("Hold", stats.hold)
	mech:SetAttribute("TurnRate", stats.turnRate)
	mech:SetAttribute("Push", toVector(stats.push))
	mech:SetAttribute("Spin", stats.spin)
	mech:SetAttribute("Jump", stats.jump)
	mech:SetAttribute("Height", stats.height)
	mech:SetAttribute("FeetLow", toVector(stats.feetLow))
	mech:SetAttribute("FeetHigh", toVector(stats.feetHigh))
end

-- Adds one part of the build to a mech, wherever the mech is now.
function MechAssembly.attach(mech: Model, build: BuildRules.Build, index: number, spot: MechLayout.Spot): BasePart
	local root = mech.PrimaryPart
	assert(root, "The mech has no root")
	local placed = build[index]
	local frame = root.CFrame * PartBlock.frame(spot)
	local block = PartBlock.create(placed.id, index, frame, placed.paint, placed.finish)
	block:SetAttribute("Reach", Aim.reach(build, index))
	block.Massless = true
	block.CollisionGroup = "Mechs"
	PartBlock.weld(root, block)
	block.Parent = mech
	return block
end

-- The caller checks the build first. The CPU ends up `height` studs above `ground`, facing the same way.
-- Set the mech's Parent to put it in the world.
function MechAssembly.create(build: BuildRules.Build, ground: CFrame): Model
	local stats = MechStats.of(build)
	local mech = Instance.new("Model")
	mech.Name = "Mech"
	mech.ModelStreamingMode = Enum.ModelStreamingMode.Atomic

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
	face.Responsiveness = 15
	face.CFrame = ground.Rotation
	face.Parent = root
	MechAssembly.setStats(mech, stats)

	for index, spot in MechLayout.place(build) do
		MechAssembly.attach(mech, build, index, spot)
	end
	mech:PivotTo(ground * CFrame.new(0, stats.height + 2, 0))
	return mech
end

return MechAssembly
