--!strict
-- Makes one part as it looks in the world and in the builder: a block from the part list, with its model on top.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local LegSkin = require("./LegSkin")
local MechLayout = require("./MechLayout")
local Paint = require("./Paint")
local Parts = require("./Parts")
local Passives = require("./Passives")

local PartBlock = {}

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

local MATERIALS: { [string]: Enum.Material } = {
	Matte = Enum.Material.SmoothPlastic,
	Metal = Enum.Material.Metal,
	Glow = Enum.Material.Neon,
	Rust = Enum.Material.CorrodedMetal,
	Tread = Enum.Material.DiamondPlate,
	Foil = Enum.Material.Foil,
	Concrete = Enum.Material.Concrete,
}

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

-- Part models keep the pieces of each channel in a folder with its name.
local function paintSkin(skin: Model, coat: Paint.Coat?, finish: number?)
	local material = materialOf(finish)
	for channel, name in Paint.CHANNELS do
		local color, folder = colorOf(coat, channel), skin:FindFirstChild(name)
		for _, item in if folder then folder:GetDescendants() else {} do
			if item:IsA("BasePart") then
				item.Color = color or item.Color
				item.Material = material or item.Material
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

-- What the pieces of a model that turn on their own are marked with, and the name of the link to each one's joint
-- on the block. `Roller` is a road wheel or sprocket of a track, which Walk rolls with the ground, and `Fan` the fan
-- of a hover pad, which it keeps spinning. A piece turns about its own middle.
local SPINNERS: { [string]: string } = { Roller = "Roller", Fan = "Fan" }

-- Lets the marked pieces of a track or a hover pad turn while the rest of the model stays. Walk finds their joints
-- through `Roller1`, `Roller2` and so on, and `Fan1` and so on. A model without marked pieces stays one piece.
local function freeSpinners(block: BasePart, skin: Model, root: BasePart)
	local isMarked = false
	for _, item in skin:GetDescendants() do
		if item:IsA("BasePart") and (item:GetAttribute("Roller") == true or item:GetAttribute("Fan") == true) then
			isMarked = true
			break
		end
	end
	if not isMarked then
		return
	end
	-- The model came welded together as one. Every piece gets held by the root instead, so none hangs on a wheel.
	for _, item in skin:GetDescendants() do
		if item:IsA("JointInstance") or item:IsA("WeldConstraint") then
			item:Destroy()
		end
	end
	local counts: { [string]: number } = {}
	for _, item in skin:GetDescendants() do
		if item:IsA("BasePart") and item ~= root then
			local hold = Instance.new("Weld")
			hold.Name = "Hold"
			hold.Part0 = root
			hold.Part1 = item
			-- Turned to the block's axes about the piece's middle, so a wheel rolls about the block's left to right
			-- line and a fan spins about its up line, however the piece was turned in the model.
			local at = root.CFrame:ToObjectSpace(item.CFrame)
			hold.C0 = CFrame.new(at.Position)
			hold.C1 = at:ToObjectSpace(CFrame.new(at.Position))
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
end

-- How a CornerWedgePart is turned so its tall edge stands where the part's back and right meet. A guess until it has
-- been seen in Studio (HANDOFF D128).
local CORNER_TURN = CFrame.Angles(0, math.rad(90), 0)

-- A shaped cube without its own model yet is shown with Roblox's wedges in its shape, so players can see which shape
-- they placed. The block stays what gets hit.
local function addShape(block: BasePart, shape: Parts.Shape)
	local skin = Instance.new("Model")
	skin.Name = "Skin"
	local size = block.Size
	local function piece(isCorner: boolean, pieceSize: Vector3, at: CFrame)
		local item: BasePart = if isCorner then Instance.new("CornerWedgePart") else Instance.new("WedgePart")
		item.Size = pieceSize
		item.CFrame = block.CFrame * at
		item.Color = block.Color
		item.Material = block.Material
		item.Anchored = false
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
	-- A wedge rises toward its back. A quarter turn makes it rise toward its right.
	local toRight = CFrame.Angles(0, math.rad(90), 0)
	if shape == "Slope" then
		piece(false, size, CFrame.identity)
	elseif shape == "InnerCorner" then
		piece(false, size, CFrame.identity)
		piece(false, Vector3.new(size.Z, size.Y, size.X), toRight)
	elseif shape == "Corner" then
		piece(true, size, CORNER_TURN)
	else
		-- Four corners, each in a quarter of the base with its tall edge in the middle.
		local quarter = Vector3.new(size.X / 2, size.Y, size.Z / 2)
		for _, side in { { 1, 1, 180 }, { 1, -1, -90 }, { -1, 1, 90 }, { -1, -1, 0 } } do
			local at = CFrame.new(side[1] * size.X / 4, 0, side[2] * size.Z / 4)
				* CFrame.Angles(0, math.rad(side[3]), 0)
			piece(true, quarter, at * CORNER_TURN)
		end
	end
	skin.Parent = block
	block.Transparency = 1
end

-- The model is only a skin. The block is what gets hit.
local function addSkin(id: string, block: BasePart, coat: Paint.Coat?, finish: number?)
	local models = ReplicatedStorage:FindFirstChild("PartModels")
	-- A part without its own model yet borrows the Junk one.
	local template = models and (models:FindFirstChild(id) or models:FindFirstChild(`Junk{Parts.jobs[id]}`))
	if not template or not template:IsA("Model") then
		local shape = Parts.list[id].shape
		if shape then
			addShape(block, shape)
		end
		return
	end
	local skin = template:Clone()
	skin.Name = "Skin"
	skin:PivotTo(block.CFrame)
	paintSkin(skin, coat, finish)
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
	joint.Parent = block
	if LegSkin.JOBS[Parts.jobs[id]] then
		LegSkin.split(block, skin, root, Parts.jobs[id])
	elseif Parts.jobs[id] == "Track" or Parts.jobs[id] == "HoverPad" then
		freeSpinners(block, skin, root)
	end
	-- A borrowed model has other pieces under the same names.
	local passive = Passives.of(id)
	if passive and passive.name == "Spin-up" and template.Name == id then
		freeRotor(block, skin, root)
	end
	skin.Parent = block
	block.Transparency = 1
end

-- Where a part sits in its mech, measured from the CPU.
function PartBlock.frame(spot: MechLayout.Spot): CFrame
	local p, r, u, b = spot.position, spot.right, spot.up, spot.back
	return CFrame.new(p.x, p.y, p.z, r.x, u.x, b.x, r.y, u.y, b.y, r.z, u.z, b.z)
end

-- `index` is the part's place in the build. The model is placed along with the block, so don't move it afterward.
function PartBlock.create(id: string, index: number, frame: CFrame, coat: Paint.Coat?, finish: number?): BasePart
	local part = Parts.list[id]
	local block = Instance.new("Part")
	block.Name = id
	block.Size = Vector3.new(part.size[1], part.size[2], part.size[3])
	block.CFrame = frame
	block.Color = colorOf(coat, 1) or COLORS[part.kind]
	block.Material = materialOf(finish) or Enum.Material.Metal
	block:SetAttribute("Index", index)
	addSkin(id, block, coat, finish)
	return block
end

return PartBlock
