--!strict
-- Turns a valid build into a mech in the world: one solid body that MechDrive can move.
local PhysicsService = game:GetService("PhysicsService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local Aim = require(Shared.Aim)
local BodyParts = require(Shared.BodyParts)
local ChassisBoxes = require(Shared.ChassisBoxes)
local BuildRules = require(Shared.BuildRules)
local Fork = require(Shared.Fork)
local MechLayout = require(Shared.MechLayout)
local MechStats = require(Shared.MechStats)
local PartBlock = require(Shared.PartBlock)
local Parts = require(Shared.Parts)
local WeaponPick = require(Shared.WeaponPick)

local MechAssembly = {}

-- Parts that broke off hit the ground but never trip a mech.
PhysicsService:RegisterCollisionGroup("Mechs")
PhysicsService:RegisterCollisionGroup("Wrecks")
PhysicsService:CollisionGroupSetCollidable("Mechs", "Wrecks", false)
-- The pieces of a dock carry pilots, but never hold a mech. Neither does a pilot who is plugged into a rig.
MechAssembly.DOCKS = "Docks"
PhysicsService:RegisterCollisionGroup(MechAssembly.DOCKS)
PhysicsService:CollisionGroupSetCollidable("Mechs", MechAssembly.DOCKS, false)

-- Roblox mass for each unit of part weight.
local MASS = 200
-- The size of the hidden parts that hold models in place, in studs.
local HIDDEN_SIZE = 0.05
local ROOT_SIZE = 16

-- The cube, of any kind of block. Those that look the same share one block, see `join`.
local CUBE = "JunkCube"
-- The parts that a block with more than one stands for, by their places in the build.
local joined: { [BasePart]: { number } } = {}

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
	mech:SetAttribute("Stance", stats.stance)
	mech:SetAttribute("TurnRate", stats.turnRate)
	mech:SetAttribute("Steer", stats.steer)
	mech:SetAttribute("CanCrouch", stats.crouch)
	mech:SetAttribute("PushAhead", stats.push.ahead)
	mech:SetAttribute("PushBack", stats.push.back)
	mech:SetAttribute("PushLeft", stats.push.left)
	mech:SetAttribute("PushRight", stats.push.right)
	mech:SetAttribute("Spin", stats.spin)
	mech:SetAttribute("Jump", stats.jump)
	mech:SetAttribute("Fly", stats.fly)
	mech:SetAttribute("AirSpeed", stats.airSpeed)
	mech:SetAttribute("Glides", stats.glides)
	mech:SetAttribute("Float", stats.float)
	local skate = stats.skate
	mech:SetAttribute("SkateSpeed", if skate then skate.speed else 0)
	mech:SetAttribute("SkateHold", if skate then skate.hold else 0)
	mech:SetAttribute("SkateClimb", if skate then skate.climb else 0)
	mech:SetAttribute("Size", stats.size)
	mech:SetAttribute("Height", stats.height)
	mech:SetAttribute("HoverGap", stats.hoverGap)
	mech:SetAttribute("FeetLow", toVector(stats.feetLow))
	mech:SetAttribute("FeetHigh", toVector(stats.feetHigh))
	mech:SetAttribute("BodyLow", toVector(stats.bodyLow))
	mech:SetAttribute("BodyHigh", toVector(stats.bodyHigh))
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

-- Hangs the model of a wheel or track, and what holds it, on a part that Walk can move down to the ground.
local function rideAxle(block: BasePart)
	local joint = block:FindFirstChild("SkinJoint")
	if not joint or not joint:IsA("Weld") then
		return
	end
	local axle = hidden(Fork.AXLE, block.CFrame)
	local weld = Instance.new("Weld")
	weld.Name = "Drop"
	weld.Part0, weld.Part1 = block, axle
	weld.Parent = axle
	for _, item in block:GetDescendants() do
		if item:IsA("Weld") and item ~= weld and item.Part0 == block then
			item.Part0 = axle
		end
	end
	axle.Parent = block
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

-- What the solid blocks of the body hang on, so all of them move with every step and no gap opens between them.
local function bodyOf(root: BasePart): BasePart
	local body = root:FindFirstChild("Body")
	return if body and body:IsA("BasePart") then body else root
end

-- Adds one part of the build to a mech, wherever the mech is now.
function MechAssembly.attach(mech: Model, build: BuildRules.Build, index: number, spot: MechLayout.Spot): BasePart
	local root = mech.PrimaryPart
	assert(root, "The mech has no root")
	local placed = build[index]
	local frame = root.CFrame * PartBlock.frame(spot)
	local block = PartBlock.create(placed.id, index, frame, placed.paint, placed.finish, root.CFrame)
	-- Legs, wheels and tracks stand on the ground. Walk moves the top of a leg along with the body.
	if BodyParts.has(placed.id) then
		ride(root, block)
	else
		rideSleeve(root, block)
		local job = Parts.jobs[placed.id]
		if job == "Wheel" or job == "Track" then
			rideAxle(block)
		end
	end
	block:SetAttribute("Reach", Aim.reach(placed.id))
	block.Massless = true
	block.CollisionGroup = "Mechs"
	PartBlock.weld(if BodyParts.bounces(block) then bodyOf(root) else root, block)
	block.Parent = mech
	return block
end

-- Whether this part can share a block with others. A cube with a model of its own can't.
local function joins(id: string): boolean
	local models = ReplicatedStorage:FindFirstChild("PartModels")
	return Parts.shape[id] == CUBE and not (models and models:FindFirstChild(CUBE))
end

-- The parts that a block stands for, by their places in the build. Most blocks are one part.
function MechAssembly.partsOf(block: BasePart): { number }
	local index = block:GetAttribute("Index")
	return joined[block] or (if typeof(index) == "number" then { index } else {})
end

-- Where a part of a shared block is now, and how big it is.
function MechAssembly.boxOf(build: BuildRules.Build, block: BasePart, index: number): (CFrame, Vector3)
	local mech, cell = block.Parent, build[index].cell
	local root = if mech and mech:IsA("Model") then mech.PrimaryPart else nil
	if not joined[block] or not root or not cell then
		return block.CFrame, block.Size
	end
	return root.CFrame * CFrame.new(toVector(MechLayout.cellMiddle(cell))), Vector3.one * MechLayout.CELL
end

-- Which part of a block is at this spot in the world.
function MechAssembly.partAt(build: BuildRules.Build, block: BasePart, at: Vector3): number?
	local parts, mech = MechAssembly.partsOf(block), block.Parent
	local root = if mech and mech:IsA("Model") then mech.PrimaryPart else nil
	if #parts < 2 or not root then
		return parts[1]
	end
	local cells: { ChassisBoxes.Cell } = {}
	for place, index in parts do
		cells[place] = assert(build[index].cell, "A shared cube has no cell")
	end
	local spot = root.CFrame:PointToObjectSpace(at) / MechLayout.CELL
	return parts[ChassisBoxes.nearest(cells, spot.X, spot.Y, spot.Z)]
end

-- Adds plain cubes to a mech, with one block for each box of cubes that look the same. Returns the block of each.
function MechAssembly.join(mech: Model, build: BuildRules.Build, indices: { number }): { [number]: BasePart }
	local root = mech.PrimaryPart
	assert(root, "The mech has no root")
	local cubes: { ChassisBoxes.Cube } = {}
	for place, index in indices do
		local placed = build[index]
		-- Only the first color shows on a cube without a model.
		local color = placed.paint and placed.paint[1]
		cubes[place] =
			{ cell = assert(placed.cell, "A cube to join has no cell"), look = `{placed.id} {color} {placed.finish}` }
	end
	local blocks: { [number]: BasePart } = {}
	for _, box in ChassisBoxes.of(cubes) do
		local low, high = MechLayout.cellMiddle(box.low), MechLayout.cellMiddle(box.high)
		local from, to = toVector(low), toVector(high)
		local parts: { number } = {}
		for place, member in box.members do
			parts[place] = indices[member]
		end
		local placed = build[parts[1]]
		local frame = root.CFrame * CFrame.new((from + to) / 2)
		local block = PartBlock.create(placed.id, parts[1], frame, placed.paint, placed.finish)
		block.Size = to - from + Vector3.one * MechLayout.CELL
		block:SetAttribute("Cubes", #parts)
		block.Massless = true
		block.CollisionGroup = "Mechs"
		PartBlock.weld(bodyOf(root), block)
		if #parts > 1 then
			joined[block] = parts
			block.Destroying:Once(function()
				joined[block] = nil
			end)
		end
		for _, index in parts do
			blocks[index] = block
		end
		block.Parent = mech
	end
	return blocks
end

-- Puts parts back on a mech that was repaired. `blocks` is the block of each part, and gets the new ones. A plain cube
-- shares a block with the cubes around it again, so a repaired mech costs no more to move than a new one.
function MechAssembly.restore(
	mech: Model,
	build: BuildRules.Build,
	spots: { MechLayout.Spot },
	blocks: { [number]: BasePart },
	back: { number }
)
	local onGrid = BuildRules.onGrid(build)
	local cubes: { number } = {}
	for _, index in back do
		if onGrid and joins(build[index].id) then
			table.insert(cubes, index)
		else
			blocks[index] = MechAssembly.attach(mech, build, index, spots[index])
		end
	end
	if #cubes == 0 then
		return
	end
	local near: { [string]: boolean } = {}
	for _, index in cubes do
		local cell = assert(build[index].cell, "A cube to join has no cell")
		for _, beside in MechLayout.beside(cell) do
			near[MechLayout.cellKey(beside)] = true
		end
	end
	local opened: { [BasePart]: boolean } = {}
	for index, block in blocks do
		local cell = build[index].cell
		if block.Parent == mech and cell and joins(build[index].id) and near[MechLayout.cellKey(cell)] then
			opened[block] = true
		end
	end
	for block in opened do
		for _, index in MechAssembly.partsOf(block) do
			table.insert(cubes, index)
		end
		block:Destroy()
	end
	for index, block in MechAssembly.join(mech, build, cubes) do
		blocks[index] = block
	end
end

-- Takes some cubes out of a shared block. Returns a loose block for each of them, not in the world yet, and the blocks
-- of the cubes that stay.
function MechAssembly.split(
	mech: Model,
	build: BuildRules.Build,
	block: BasePart,
	out: { number }
): ({ [number]: BasePart }, { [number]: BasePart })
	local loose: { [number]: BasePart } = {}
	for _, index in out do
		local placed = build[index]
		local frame = MechAssembly.boxOf(build, block, index)
		local cube = PartBlock.create(placed.id, index, frame, placed.paint, placed.finish)
		cube.AssemblyLinearVelocity = block:GetVelocityAtPosition(frame.Position)
		loose[index] = cube
	end
	local left: { number } = {}
	for _, index in MechAssembly.partsOf(block) do
		if not loose[index] then
			table.insert(left, index)
		end
	end
	block:Destroy()
	return loose, MechAssembly.join(mech, build, left)
end

-- The caller checks the build first. The mech stands on `ground`, facing the same way, with as much of it on the left as on
-- the right and in front as behind. Many builds reach further to one side of the grid's middle than to the other.
-- Set the mech's Parent to put it in the world.
function MechAssembly.create(build: BuildRules.Build, ground: CFrame): Model
	local stats = MechStats.of(build)
	local mech = Instance.new("Model")
	mech.Name = "Mech"
	mech.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	local ids: { string } = {}
	for _, placed in build do
		table.insert(ids, placed.id)
	end
	-- The kinds of gun in the order of their keys, which stays when guns are shot off.
	mech:SetAttribute("Kinds", table.concat(WeaponPick.kinds(ids), " "))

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

	-- The models of everything but legs, wheels and tracks hang on this instead of on their blocks. Walk moves its `Bounce` joint on
	-- each player's device, so the body drops and leans with every step while the blocks that get hit stay put.
	-- It is a motor, because moving a weld that carries a thousand pieces makes Roblox rebuild them every frame.
	local body = hidden("Body", root.CFrame)
	local bounce = Instance.new("Motor6D")
	bounce.Name = "Bounce"
	bounce.Part0 = root
	bounce.Part1 = body
	bounce.Parent = root
	body.Parent = root

	local cubes: { number } = {}
	local onGrid = BuildRules.onGrid(build)
	local spots = MechLayout.place(build)
	for index, spot in spots do
		if onGrid and joins(build[index].id) then
			table.insert(cubes, index)
		else
			MechAssembly.attach(mech, build, index, spot)
		end
	end
	MechAssembly.join(mech, build, cubes)
	local low, high = MechLayout.bounds(build, spots)
	-- Right on the ground: mechs in docks and on lifts are anchored, so nothing would let them drop the last bit.
	mech:PivotTo(ground * CFrame.new(-(low.x + high.x) / 2, stats.height, -(low.z + high.z) / 2))
	return mech
end

return MechAssembly
