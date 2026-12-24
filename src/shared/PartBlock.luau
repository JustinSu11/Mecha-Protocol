--!strict
-- Makes one part as it looks in the world and in the builder: a block from the part list, with its model on top.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ArmSkin = require("./ArmSkin")
local Barrel = require("./Barrel")
local Chassis = require("./Chassis")
local EffectColor = require("./EffectColor")
local Fork = require("./Fork")
local LegSkin = require("./LegSkin")
local MechLayout = require("./MechLayout")
local Paint = require("./Paint")
local Parts = require("./Parts")
local Passives = require("./Passives")
local ShapePieces = require("./ShapePieces")
local ShowpieceScenes = require("./ShowpieceScenes")
local Upright = require("./Upright")

local PartBlock = {}

-- Block colors for parts that have no model yet.
local COLORS: { [Parts.Kind]: Color3 } = {
	Structure = Color3.fromRGB(130, 130, 135),
	Movement = Color3.fromRGB(70, 110, 170),
	Weapon = Color3.fromRGB(180, 60, 50),
	Utility = Color3.fromRGB(80, 150, 90),
}

local MATERIALS: { [string]: Enum.Material } = {
	Matte = Enum.Material.SmoothPlastic,
	Metal = Enum.Material.Metal,
	Glow = Enum.Material.Neon,
	Rust = Enum.Material.CorrodedMetal,
	Tread = Enum.Material.DiamondPlate,
	Foil = Enum.Material.Foil,
	Concrete = Enum.Material.Concrete,
}

-- How much of its block a mesh has to fill along each side to be the block itself, and how many studs its middle may be off.
local FILLS = 0.985
local OFF_MIDDLE = 0.1

function PartBlock.weld(to: BasePart, part: BasePart)
	local joint = Instance.new("WeldConstraint")
	joint.Part0 = to
	joint.Part1 = part
	joint.Parent = part
end

-- The color a coat gives one channel, or nothing if that piece stays as it came.
local function colorOf(coat: Paint.Coat?, channel: number): Color3?
	local color = coat and Paint.palette[coat[channel]]
	return if color then Color3.fromRGB(color.rgb[1], color.rgb[2], color.rgb[3]) else nil
end

-- The material of a finish, or nothing if the part stays as it came.
local function materialOf(finish: number?): Enum.Material?
	local name = finish and Paint.FINISHES[finish]
	return if name then MATERIALS[name] else nil
end

-- How dark the second color of an unpainted body block is, next to its first.
local SHADE = 0.8

-- The color of a body block before it is painted.
local function bareColor(id: string, channel: number): Color3?
	local kind = Chassis.kind(Parts.block[id] or "")
	if not kind or channel > 2 then
		return nil
	end
	local color = Color3.fromRGB(kind.color[1], kind.color[2], kind.color[3])
	return if channel == 1 then color else color:Lerp(Color3.new(), 1 - SHADE)
end

-- The pattern of a block's kind goes on metal. A finish the player picked goes over it.
local function surfaceOf(id: string, finish: number?): string?
	local kind = Chassis.kind(Parts.block[id] or "")
	return if kind and not materialOf(finish) then kind.surface else nil
end

-- Roblox lays the tiles of a mesh out from its middle, so on a mesh of one cell the edges of the tiles would cross in the
-- middle of each side. These meshes get the same pattern moved by half a tile.
local HALF = "Half"

-- The glowing pieces of a model keep their own color until the player picks one for the effects. Newer models have them in
-- a folder Glow, and older ones among the hardware, so this goes by their material.
local function paintGlow(skin: Model, coat: Paint.Coat?)
	local color = EffectColor.of(coat and coat[EffectColor.CHANNEL])
	for _, item in if color then skin:GetDescendants() else {} do
		if item:IsA("BasePart") and item.Material == Enum.Material.Neon and color then
			item.Color = Color3.fromRGB(color[1], color[2], color[3])
		end
	end
end

-- Part models keep the pieces of each channel in a folder with its name. The effects have none: their pieces glow.
local function paintSkin(id: string, skin: Model, coat: Paint.Coat?, finish: number?)
	paintGlow(skin, coat)
	local surface = surfaceOf(id, finish)
	local material = materialOf(finish)
	local centered = Parts.list[id].size[1] == MechLayout.CELL
	for channel, name in Paint.CHANNELS do
		local color, folder = colorOf(coat, channel) or bareColor(id, channel), skin:FindFirstChild(name)
		for _, item in if folder then folder:GetDescendants() else {} do
			if item:IsA("BasePart") then
				item.Color = color or item.Color
				item.Material = material or item.Material
				if surface then
					item.Material = Enum.Material.Metal
					item.MaterialVariant = if centered and item:IsA("MeshPart") then surface .. HALF else surface
				end
			end
		end
	end
end

-- Lets the barrels of a rotary gun turn while the rest of the model stays. Turrets finds their joint through `Rotor`.
local function freeRotor(block: BasePart, skin: Model, root: BasePart)
	local folder = skin:FindFirstChild("Secondary")
	local rotor = folder and folder:FindFirstChild("Body_Secondary")
	if not rotor or not rotor:IsA("BasePart") then
		return
	end
	-- The model came welded together as one. Every piece gets held by the root instead, so none hangs on the barrels.
	for _, item in skin:GetDescendants() do
		if item:IsA("JointInstance") or item:IsA("WeldConstraint") then
			item:Destroy()
		end
	end
	for _, item in skin:GetDescendants() do
		if item:IsA("BasePart") and item ~= root then
			local hold = Instance.new("Weld")
			hold.Name = "Hold"
			hold.Part0 = root
			hold.Part1 = item
			hold.C0 = root.CFrame:ToObjectSpace(item.CFrame)
			hold.Parent = item
			if item == rotor then
				-- The barrels turn by changing C0, so this keeps how they started.
				hold:SetAttribute("Rest", hold.C0)
				local link = Instance.new("ObjectValue")
				link.Name = "Rotor"
				link.Value = hold
				link.Parent = block
			end
		end
	end
end

-- Gives every piece of a model a joint of its own, so that the scene of the part can move some of them
-- (src/client/ShowpiecePlayer.luau).
local function loosen(skin: Model, root: BasePart)
	for _, item in skin:GetDescendants() do
		if item:IsA("JointInstance") or item:IsA("WeldConstraint") then
			item:Destroy()
		end
	end
	for _, item in skin:GetDescendants() do
		if item:IsA("BasePart") and item ~= root then
			local hold = Instance.new("Weld")
			hold.Name = "Hold"
			hold.Part0, hold.Part1 = root, item
			hold.C0 = root.CFrame:ToObjectSpace(item.CFrame)
			hold.Parent = item
		end
	end
end

-- What the pieces of a model that turn on their own are marked with, and the name of the link to each one's joint
-- on the block. `Roller` is a road wheel or sprocket of a track, which Walk rolls with the ground, and `Fan` the fan
-- of a hover pad, the rotor of a drone, or the blades of a rotor or a wing, which it keeps spinning. A piece turns
-- about its own middle, and everything on a rotor about the middle of the block, because its blades and what glows on
-- them share one hub. `Belt` is a row of links of the belt around a track, which goes ahead or bends about its pivot.
local SPINNERS: { [string]: string } = { Roller = "Roller", Fan = "Fan", Belt = "Belt" }
-- The types whose models can have marked pieces.
local SPINS: { [string]: boolean } = { Track = true, HoverPad = true, Drone = true, Rotor = true, Wing = true }

-- Lets the marked pieces of a track, a hover pad, a drone, a rotor or a wing turn while the rest of the model stays. Walk finds their joints
-- through `Roller1`, `Roller2` and so on, and `Fan1` or `Belt1` and so on. A model without marked pieces stays one piece,
-- and this returns false.
-- A fan turns about its up line. The propeller at the nose of a drone, which is thinnest from front to back, turns about that line.
local function freeSpinners(block: BasePart, skin: Model, root: BasePart, job: string): boolean
	local isMarked = false
	for _, item in skin:GetDescendants() do
		for mark in SPINNERS do
			isMarked = isMarked or item:IsA("BasePart") and item:GetAttribute(mark) == true
		end
	end
	if not isMarked then
		return false
	end
	-- The model came welded together as one. Every piece gets held by the root instead, so none hangs on a wheel.
	for _, item in skin:GetDescendants() do
		if item:IsA("JointInstance") or item:IsA("WeldConstraint") then
			item:Destroy()
		end
	end
	local counts: { [string]: number } = {}
	-- The model hangs in the block by the pivot of its root.
	local hub = root.PivotOffset.Position
	for _, item in skin:GetDescendants() do
		if item:IsA("BasePart") and item ~= root then
			local hold = Instance.new("Weld")
			hold.Name = "Hold"
			hold.Part0 = root
			hold.Part1 = item
			-- Turned to the block's axes about the piece's middle, so a wheel rolls about the block's left to right
			-- line and a fan spins about its up line, however the piece was turned in the model.
			local at = root.CFrame:ToObjectSpace(item.CFrame)
			local isFan = item:GetAttribute("Fan") == true
			local isPropeller = job == "Drone" and isFan and item.Size.Z < item.Size.Y
			local middle = at.Position
			if job == "Rotor" and isFan then
				middle = Vector3.new(hub.X, middle.Y, hub.Z)
			end
			hold.C0 = CFrame.new(middle) * CFrame.Angles(if isPropeller then math.pi / 2 else 0, 0, 0)
			hold.C1 = at:ToObjectSpace(hold.C0)
			if item:GetAttribute("Belt") == true then
				hold.C0, hold.C1 = at * item.PivotOffset, item.PivotOffset
			end
			hold.Parent = item
			for mark, name in SPINNERS do
				if item:GetAttribute(mark) == true then
					counts[name] = (counts[name] or 0) + 1
					hold:SetAttribute("Rest", hold.C0)
					local link = Instance.new("ObjectValue")
					link.Name = `{name}{counts[name]}`
					link.Value = hold
					link.Parent = block
					break
				end
			end
		end
	end
	return true
end

-- A shaped cube without its own model yet is shown with Roblox's wedges and blocks in its shape, so players can see which shape
-- they placed. The block stays what gets hit.
local function addShape(block: BasePart, pieces: { ShapePieces.Piece })
	local skin = Instance.new("Model")
	skin.Name = "Skin"
	local size = block.Size
	for _, piece in pieces do
		local item: BasePart = if piece.kind == "Corner"
			then Instance.new("CornerWedgePart")
			elseif piece.kind == "Wedge" then Instance.new("WedgePart")
			else Instance.new("Part")
		local at = CFrame.new(Vector3.new(piece.at[1], piece.at[2], piece.at[3]) * size)
			* CFrame.Angles(0, math.rad(piece.yaw), 0)
		item.Size = Vector3.new(piece.size[1], piece.size[2], piece.size[3]) * size
		item.CFrame = block.CFrame * at
		item.Color = block.Color
		item.Material = block.Material
		item.MaterialVariant = block.MaterialVariant
		item.Massless = true
		item.CanCollide = false
		item.CanTouch = false
		item.CanQuery = false
		local hold = Instance.new("Weld")
		hold.Part0 = block
		hold.Part1 = item
		hold.C0 = at
		hold.Parent = item
		item.Parent = skin
	end
	skin.Parent = block
	block.Transparency = 1
end

-- The model of a part for the left of a mech, if it has one. A part can't be flipped, so arms and many guns have two models: that
-- one has `Left` after the name of the part.
local function leftOf(id: string): Model?
	local models = ReplicatedStorage:FindFirstChild("PartModels")
	if not models then
		return nil
	end
	local full = if RunService:IsClient() then models:FindFirstChild(`{id}Left{Upright.FULL}`) else nil
	local junk = if Parts.jobs[id] == "Fist" then models:FindFirstChild("JunkFistLeft") else nil
	local left = full or models:FindFirstChild(`{id}Left`) or junk
	return if left and left:IsA("Model") then left else nil
end

-- The model that a part has in every fight. One without its own yet borrows the one of its first design, or else the Junk one.
local function plainOf(id: string): Model?
	local models = ReplicatedStorage:FindFirstChild("PartModels")
	local template = models
		and (
			models:FindFirstChild(Parts.shape[id] or id)
			or models:FindFirstChild(Parts.first[id])
			or models:FindFirstChild(`Junk{Parts.jobs[id]}`)
		)
	return if template and template:IsA("Model") then template else nil
end

-- The model that a part shows here.
local function templateOf(id: string, isLeft: boolean?): Model?
	-- Cubes stay plain blocks, so that they can be joined and the pattern starts at their edge.
	if Parts.block[id] and (Parts.shape[id] == "JunkCube" or Parts.shape[id] == "JunkFrame") then
		return nil
	end
	local models = ReplicatedStorage:FindFirstChild("PartModels")
	local left = if isLeft then leftOf(id) else nil
	if left then
		return left
	end
	-- The builder and the shop show showpieces in full. In a fight, src/client/FullSkin.luau does that up close.
	local full = models and models:FindFirstChild(id .. Upright.FULL)
	local template = if full and RunService:IsClient() then full else plainOf(id)
	return if template and template:IsA("Model") then template else nil
end

-- What players can see of a model, measured from its middle.
local function piecesOf(model: Model): { Barrel.Piece }
	local pieces: { Barrel.Piece } = {}
	-- A model that is still on its way to this player can come before its middle does.
	local root = model.PrimaryPart
	for _, item in if root then model:GetDescendants() else {} do
		if root and item:IsA("BasePart") and item.Transparency < 1 then
			table.insert(pieces, { at = root.CFrame:ToObjectSpace(item.CFrame), size = item.Size })
		end
	end
	return pieces
end

-- Whether a part shows as more than a plain block.
function PartBlock.hasModel(id: string): boolean
	return templateOf(id) ~= nil
end

-- The piece of a model that can be the block itself: it gets hit as a box, and that box is the block's.
local function bodyOf(skin: Model, root: BasePart, size: Vector3): MeshPart?
	for _, name in Paint.CHANNELS do
		local folder = skin:FindFirstChild(name)
		for _, item in if folder then folder:GetDescendants() else {} do
			if not item:IsA("MeshPart") or item.CollisionFidelity ~= Enum.CollisionFidelity.Box then
				continue
			end
			local off, share = root.CFrame:ToObjectSpace(item.CFrame).Position, item.Size / size
			if off.Magnitude <= OFF_MIDDLE and math.min(share.X, share.Y, share.Z) >= FILLS then
				return item
			end
		end
	end
	return nil
end

-- Moving blocks are what slows a big fight down, and a mech can have hundreds of body parts. So the biggest mesh of a
-- body part is also the block that gets hit, and the rest hangs right on it. If no mesh fills the block, it stays hidden.
local function fused(id: string, size: Vector3, frame: CFrame, coat: Paint.Coat?, finish: number?): BasePart?
	local template = templateOf(id)
	if Parts.list[id].kind ~= "Structure" or not template then
		return nil
	end
	-- A showpiece keeps its whole skin, because its full model has to fit over it.
	local models = ReplicatedStorage:FindFirstChild("PartModels")
	if models and models:FindFirstChild(id .. Upright.FULL) then
		return nil
	end
	local skin = template:Clone()
	local root = skin.PrimaryPart
	assert(root, `The model for {id} has no PrimaryPart`)
	skin.Name = "Skin"
	paintSkin(id, skin, coat, finish)
	for _, item in skin:GetDescendants() do
		if item:IsA("JointInstance") or item:IsA("WeldConstraint") then
			item:Destroy()
		end
	end
	local body = bodyOf(skin, root, size)
	local block: BasePart = body or Instance.new("Part")
	-- Fills its cells to the edge, and the other pieces grow along.
	local grow = if body then size / body.Size else Vector3.one
	block.Parent = nil
	if not body then
		block.Transparency = 1
	end
	local hasMore = false
	for _, item in skin:GetDescendants() do
		if not item:IsA("BasePart") or item == root then
			continue
		end
		hasMore = true
		local at = root.CFrame:ToObjectSpace(item.CFrame)
		local hold = Instance.new("Weld")
		hold.Name = "Hold"
		hold.Part0 = block
		hold.Part1 = item
		hold.C0 = at.Rotation + at.Position * grow
		item.Size *= grow
		item.CFrame = frame * hold.C0
		item.Anchored = false
		item.Massless = true
		item.CanCollide, item.CanTouch, item.CanQuery = false, false, false
		hold.Parent = item
	end
	root:Destroy()
	block.Size = size
	block.CFrame = frame
	block.Anchored = false
	block.CanCollide, block.CanTouch, block.CanQuery = true, true, true
	if hasMore then
		skin.Parent = block
	end
	return block
end

-- Whether the model of this wheel has something on one side that holds it.
local function hasFork(id: string): boolean
	local template = templateOf(id)
	for _, item in if template then template:GetDescendants() else {} do
		if item:GetAttribute(Fork.ATTRIBUTE) == true then
			return true
		end
	end
	return false
end

-- The model is only a skin. The block is what gets hit.
local function addSkin(id: string, block: BasePart, coat: Paint.Coat?, finish: number?)
	local roll = block:GetAttribute("Roll")
	local isArm = Parts.jobs[id] == "Fist"
	-- An arm hangs from the left of a mech by the half turn that `MechLayout.gridSpot` gives it there, and so does a gun.
	local template = templateOf(id, roll == 180 and (isArm or Barrel.isMirrored(id)))
	if not template then
		local shape = Parts.list[id].shape
		local pieces = shape and ShapePieces.of(shape)
		if pieces then
			addShape(block, pieces)
		end
		return
	end
	local skin = template:Clone()
	skin.Name = "Skin"
	-- Whose model it is, because a part can borrow one.
	skin:SetAttribute("Model", template.Name)
	skin:PivotTo(block.CFrame)
	paintSkin(id, skin, coat, finish)
	local scene = block:GetAttribute(Upright.ATTRIBUTE)
	if typeof(scene) == "CFrame" then
		Upright.turn(skin, block.CFrame, scene)
	end
	for _, item in skin:GetDescendants() do
		if item:IsA("BasePart") then
			item.Anchored = false
			item.Massless = true
			item.CanCollide = false
			item.CanTouch = false
			item.CanQuery = false
		end
	end
	local root = skin.PrimaryPart
	assert(root, `The model for {id} has no PrimaryPart`)
	-- The model is already welded together, so this one joint holds all of it. Guns and wheels move by turning it.
	local joint = Instance.new("Weld")
	joint.Name = "SkinJoint"
	joint.Part0 = block
	joint.Part1 = root
	local turned = if typeof(roll) == "number" then roll else 0
	-- Measured on the model that fights show, also where this device shows the full one. So a gun sits the same in the
	-- builder, and stays where it is when one model takes the place of the other.
	local plain = if Barrel.settles(id) then plainOf(id) else nil
	local air = if plain then Barrel.air(block.Size.X, turned, piecesOf(plain)) else 0
	if air > 0 then
		block:SetAttribute("MountAir", air)
	end
	if turned ~= 0 or air > 0 then
		joint.C0 = CFrame.Angles(0, 0, math.rad(turned)) + Barrel.seat(block)
		skin:PivotTo(block.CFrame * joint.C0)
	end
	if block:GetAttribute(Fork.FLIPPED) == true then
		-- On the side of the model, because Walk rolls the wheel with the other one.
		joint.C1 = Fork.turn(block)
		skin:PivotTo(block.CFrame * Fork.turn(block))
	end
	joint.Parent = block
	if LegSkin.JOBS[Parts.jobs[id]] then
		LegSkin.split(block, skin, root, Parts.jobs[id])
	elseif isArm then
		ArmSkin.split(block, skin, root)
	elseif not (SPINS[Parts.jobs[id]] and freeSpinners(block, skin, root, Parts.jobs[id])) then
		local own = ShowpieceScenes[id]
		if own and own.meshes then
			loosen(skin, root)
		end
	end
	if Parts.jobs[id] == "Wheel" then
		Fork.hold(block, skin, root)
	end
	-- A borrowed model has other pieces under the same names.
	local passive = Passives.of(id)
	if passive and passive.name == "Spin-up" and (template.Name == id or template.Name == `{id}Left`) then
		freeRotor(block, skin, root)
	end
	skin.Parent = block
	block.Transparency = 1
end

-- Where a part sits in its mech, measured from the middle of the mech.
function PartBlock.frame(spot: MechLayout.Spot): CFrame
	local p, r, u, b = spot.position, spot.right, spot.up, spot.back
	return CFrame.new(p.x, p.y, p.z, r.x, u.x, b.x, r.y, u.y, b.y, r.z, u.z, b.z)
end

-- `index` is the part's place in the build. The model is placed along with the block, so don't move it afterward.
-- `middle` is the mech's own frame, when `frame` is in the world and the mech can face any way.
function PartBlock.create(
	id: string,
	index: number,
	frame: CFrame,
	coat: Paint.Coat?,
	finish: number?,
	middle: CFrame?
): BasePart
	local part = Parts.list[id]
	local size = Vector3.new(part.size[1], part.size[2], part.size[3])
	local whole = fused(id, size, frame, coat, finish)
	if whole then
		whole.Name = id
		whole:SetAttribute("Index", index)
		return whole
	end
	local block = Instance.new("Part")
	block.Name = id
	if Parts.jobs[id] == "Wheel" then
		-- Round like the wheel. The corners of a box would catch on the ground and hold a leaning car upright.
		block.Shape = Enum.PartType.Cylinder
	end
	block.Size = size
	block.CFrame = frame
	block.Color = colorOf(coat, 1) or bareColor(id, 1) or COLORS[part.kind]
	block.Material = materialOf(finish) or Enum.Material.Metal
	block.MaterialVariant = surfaceOf(id, finish) or ""
	block:SetAttribute("Index", index)
	-- The devices of the players around it color its flames, sparks and current with this.
	local effects = coat and coat[EffectColor.CHANNEL] or 0
	if effects ~= 0 then
		block:SetAttribute(EffectColor.ATTRIBUTE, effects)
	end
	-- How the part sits on its mech.
	local own = if middle then middle:ToObjectSpace(frame) else frame
	-- Without its mirror image, a gun stays the way its foot holds it. A wing still stands upright with its front ahead,
	-- though its thick end then points out.
	local stands = leftOf(id) ~= nil or not Barrel.isMirrored(id) or Parts.jobs[id] == "Wing"
	local roll = if stands then Barrel.roll(id, own) else 0
	if roll > 0 then
		block:SetAttribute("Roll", roll)
	end
	block:SetAttribute("Axis", Barrel.axis(id, own, roll))
	local scene = Upright.of(id, own)
	if scene then
		block:SetAttribute(Upright.ATTRIBUTE, scene)
	end
	if Parts.jobs[id] == "Wheel" and Fork.isInward(frame) and hasFork(id) then
		block:SetAttribute(Fork.FLIPPED, true)
	end
	addSkin(id, block, coat, finish)
	return block
end

return PartBlock
