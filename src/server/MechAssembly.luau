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
local Parts = require(Shared.Parts)

local MechAssembly = {}

-- Parts that broke off hit the ground but never trip a mech.
PhysicsService:RegisterCollisionGroup("Mechs")
PhysicsService:RegisterCollisionGroup("Wrecks")
PhysicsService:CollisionGroupSetCollidable("Mechs", "Wrecks", false)

-- Roblox mass for each unit of part weight.
local MASS = 200
-- The size of the hidden parts that hold models in place, in studs.
local HIDDEN_SIZE = 0.05
local ROOT_SIZE = 16

local function toVector(v: MechLayout.Vec): Vector3
	return Vector3.new(v.x, v.y, v.z)
end

-- Tells MechDrive how this mech moves. Call it again whenever the mech loses parts.
function MechAssembly.setStats(mech: Model, stats: MechStats.Stats)
	mech:SetAttribute("Speed", stats.speed)
	mech:SetAttribute("Climb", stats.climb)
	mech:SetAttribute("Hold", stats.hold)
	mech:SetAttribute("Heft", stats.heft)
	mech:SetAttribute("Balance", stats.balance)
	mech:SetAttribute("TurnRate", stats.turnRate)
	mech:SetAttribute("Steer", stats.steer)
	mech:SetAttribute("CanCrouch", stats.crouch)
	mech:SetAttribute("Push", toVector(stats.push))
	mech:SetAttribute("Spin", stats.spin)
	mech:SetAttribute("Jump", stats.jump)
	mech:SetAttribute("Fly", stats.fly)
	mech:SetAttribute("Float", stats.float)
	local skate = stats.skate
	mech:SetAttribute("SkateSpeed", if skate then skate.speed else 0)
	mech:SetAttribute("SkateHold", if skate then skate.hold else 0)
	mech:SetAttribute("SkateClimb", if skate then skate.climb else 0)
	mech:SetAttribute("Height", stats.height)
	mech:SetAttribute("HoverGap", stats.hoverGap)
	mech:SetAttribute("FeetLow", toVector(stats.feetLow))
	mech:SetAttribute("FeetHigh", toVector(stats.feetHigh))
end

-- A part that only holds models in place. It weighs nothing and nothing can hit it.
local function hidden(name: string, at: CFrame): BasePart
	local part = Instance.new("Part")
	part.Name = name
	part.Size = Vector3.one * HIDDEN_SIZE
	part.Transparency = 1
	part.Massless = true
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	part.CFrame = at
	return part
end

-- Moves a part's model from its block onto the mech's body, so it bounces with every step. The block that gets hit
-- stays where it is. `MechAssembly.release` undoes this.
local function ride(root: BasePart, block: BasePart)
	local body, joint = root:FindFirstChild("Body"), block:FindFirstChild("SkinJoint")
	if not body or not body:IsA("BasePart") or not joint or not joint:IsA("Weld") then
		return
	end
	local mount = hidden("Mount", block.CFrame)
	PartBlock.weld(body, mount)
	joint.Part0 = mount
	mount.Parent = block
end

-- The weld of the sleeve around a leg's hip, for a model that has one. The model marks it with `BodySocket`.
local function sleeveHold(block: BasePart): Weld?
	local skin = block:FindFirstChild("Skin")
	for _, item in if skin then skin:GetDescendants() else {} do
		if item:GetAttribute("BodySocket") == true then
			local hold = item:FindFirstChild("Hold")
			return if hold and hold:IsA("Weld") then hold else nil
		end
	end
	return nil
end

-- Hangs the sleeve on the mech's body, so no gap opens above the thigh when the body bounces.
local function rideSleeve(root: BasePart, block: BasePart)
	local body, hold = root:FindFirstChild("Body"), sleeveHold(block)
	if body and body:IsA("BasePart") and hold then
		hold:SetAttribute("OwnC0", hold.C0)
		-- Measured from the root, because the body may be in the middle of a step.
		hold.C0 = root.CFrame:ToObjectSpace(block.CFrame) * hold.C0
		hold.Part0 = body
	end
end

-- Call when a part breaks off: its model goes with its block from here on.
function MechAssembly.release(block: BasePart)
	local mount, joint = block:FindFirstChild("Mount"), block:FindFirstChild("SkinJoint")
	if mount and joint and joint:IsA("Weld") then
		joint.Part0 = block
		mount:Destroy()
	end
	local hold = sleeveHold(block)
	local own = hold and hold:GetAttribute("OwnC0")
	if hold and typeof(own) == "CFrame" and joint and joint:IsA("Weld") then
		hold.C0 = own
		hold.Part0 = joint.Part1
		hold:SetAttribute("OwnC0", nil)
	end
end

-- Adds one part of the build to a mech, wherever the mech is now.
function MechAssembly.attach(mech: Model, build: BuildRules.Build, index: number, spot: MechLayout.Spot): BasePart
	local root = mech.PrimaryPart
	assert(root, "The mech has no root")
	local placed = build[index]
	local frame = root.CFrame * PartBlock.frame(spot)
	local block = PartBlock.create(placed.id, index, frame, placed.paint, placed.finish)
	-- Legs, wheels and the like stand on the ground. Walk moves the top of a leg along with the body.
	if Parts.list[placed.id].kind ~= "Movement" then
		ride(root, block)
	else
		rideSleeve(root, block)
	end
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

	-- The models of everything but the legs hang on this instead of on their blocks. Walk moves its `Bounce` joint on
	-- each player's device, so the body drops and leans with every step while the blocks that get hit stay put.
	-- It is a motor, because moving a weld that carries a thousand pieces makes Roblox rebuild them every frame.
	local body = hidden("Body", root.CFrame)
	local bounce = Instance.new("Motor6D")
	bounce.Name = "Bounce"
	bounce.Part0 = root
	bounce.Part1 = body
	bounce.Parent = root
	body.Parent = root

	for index, spot in MechLayout.place(build) do
		MechAssembly.attach(mech, build, index, spot)
	end
	mech:PivotTo(ground * CFrame.new(0, stats.height + 2, 0))
	return mech
end

return MechAssembly
