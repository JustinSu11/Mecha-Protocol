--!strict
-- Makes one part as it looks in the world and in the builder: a block from the part list, with its model on top.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local MechLayout = require("./MechLayout")
local Parts = require("./Parts")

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

function PartBlock.weld(to: BasePart, part: BasePart)
	local joint = Instance.new("WeldConstraint")
	joint.Part0 = to
	joint.Part1 = part
	joint.Parent = part
end

-- The model is only a skin. The block is what gets hit.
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
		end
	end
	local root = skin.PrimaryPart
	assert(root, `The model for {id} has no PrimaryPart`)
	-- The model is already welded together, so this one joint holds all of it. Legs and wheels move by turning it.
	local joint = Instance.new("Weld")
	joint.Name = "SkinJoint"
	joint.Part0 = block
	joint.Part1 = root
	joint.Parent = block
	skin.Parent = block
	block.Transparency = 1
end

-- Where a part sits in its mech, measured from the CPU.
function PartBlock.frame(spot: MechLayout.Spot): CFrame
	local p, r, u, b = spot.position, spot.right, spot.up, spot.back
	return CFrame.new(p.x, p.y, p.z, r.x, u.x, b.x, r.y, u.y, b.y, r.z, u.z, b.z)
end

-- `index` is the part's place in the build. The model is placed along with the block, so don't move it afterward.
function PartBlock.create(id: string, index: number, frame: CFrame): BasePart
	local part = Parts.list[id]
	local block = Instance.new("Part")
	block.Name = id
	block.Size = Vector3.new(part.size[1], part.size[2], part.size[3])
	block.CFrame = frame
	block.Color = COLORS[part.kind]
	block.Material = Enum.Material.Metal
	block:SetAttribute("Index", index)
	addSkin(id, block)
	return block
end

return PartBlock
