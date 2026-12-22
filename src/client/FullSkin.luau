--!strict
-- Every mech carries the light model of a showpiece part, without bones. This device puts the full one over it on the few it
-- shows moving, and takes it off again. A mech in the builder has the full one already.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Fork = require(Shared:WaitForChild("Fork"))
local Upright = require(Shared:WaitForChild("Upright"))

local FullSkin = {}

-- The full model, and the light pieces it covers with how see-through each one was.
export type Cover = { skin: Model, under: { [BasePart]: number } }

local function templateOf(id: string): Model?
	local models = ReplicatedStorage:FindFirstChild("PartModels")
	local found = models and models:FindFirstChild(id .. Upright.FULL)
	return if found and found:IsA("Model") then found else nil
end

function FullSkin.has(id: string): boolean
	return templateOf(id) ~= nil
end

-- The full model gets the paint of the light one, one channel after the other.
function FullSkin.paintLike(full: Model, skin: Model)
	for _, folder in full:GetChildren() do
		local own = skin:FindFirstChild(folder.Name)
		local like = own and own:FindFirstChildWhichIsA("BasePart", true)
		for _, item in if like then folder:GetDescendants() else {} do
			if like and item:IsA("BasePart") then
				item.Color, item.Material, item.MaterialVariant = like.Color, like.Material, like.MaterialVariant
			end
		end
	end
end

-- Shows the full model of this block, or returns nothing if the place has none. Cloaks don't notice what changes here, because
-- they hide things in another way.
function FullSkin.put(block: BasePart, skin: Model): Cover?
	local template, root = templateOf(block.Name), skin.PrimaryPart
	if not template or not root then
		return nil
	end
	local full = template:Clone()
	full.Name = "FullSkin"
	full:PivotTo(root.CFrame)
	FullSkin.paintLike(full, skin)
	local scene = block:GetAttribute(Upright.ATTRIBUTE)
	if typeof(scene) == "CFrame" then
		Upright.turn(full, root.CFrame, scene)
	end
	for _, item in full:GetDescendants() do
		if item:IsA("BasePart") then
			item.Anchored, item.Massless = false, true
			item.CanCollide, item.CanTouch, item.CanQuery = false, false, false
		end
	end
	local middle = full.PrimaryPart
	assert(middle, `The full model for {block.Name} has no PrimaryPart`)
	local weld = Instance.new("Weld")
	weld.Part0, weld.Part1 = root, middle
	weld.Parent = middle
	Fork.hold(block, full, middle)
	full.Parent = block
	local under: { [BasePart]: number } = {}
	for _, item in skin:GetDescendants() do
		if item:IsA("BasePart") then
			under[item] = item.Transparency
			item.Transparency = 1
		end
	end
	return { skin = full, under = under }
end

function FullSkin.take(cover: Cover)
	cover.skin:Destroy()
	for item, clear in cover.under do
		item.Transparency = clear
	end
end

return FullSkin
