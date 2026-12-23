--!strict
-- Every mech carries the light model of a showpiece part, without bones. This device puts the full one over it on the few it
-- shows moving, and takes it off again. A mech in the builder has the full one already.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Fork = require(Shared:WaitForChild("Fork"))
local Upright = require(Shared:WaitForChild("Upright"))

local FullSkin = {}

-- The full model, and the light pieces it covers with how see-through each one was. Where nothing in it has bones, `over` are the
-- finer meshes that lie on the ones of the light model, and `skin` stays the light one.
export type Cover = { skin: Model, under: { [BasePart]: number }, over: { BasePart } }

local function templateOf(id: string): Model?
	local models = ReplicatedStorage:FindFirstChild("PartModels")
	local found = models and models:FindFirstChild(id .. Upright.FULL)
	-- A model that is still on its way to this player can come before its middle does.
	return if found and found:IsA("Model") and found.PrimaryPart then found else nil
end

-- Whether this is an arm or a gun on the left of a mech, which has a model of its own: `Left` comes after the name of the part.
function FullSkin.isLeft(block: BasePart, skin: Model): boolean
	local whose = skin:GetAttribute("Model")
	return whose == `{block.Name}Left` or whose == `{block.Name}Left{Upright.FULL}`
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
	return { skin = full, under = under, over = {} }
end

-- The meshes of a model by name. The invisible middle isn't one.
local function meshesOf(model: Model): { [string]: MeshPart }
	local found: { [string]: MeshPart } = {}
	for _, item in model:GetDescendants() do
		if item:IsA("MeshPart") and item ~= model.PrimaryPart then
			found[item.Name] = item
		end
	end
	return found
end

-- Lays the finer mesh over each mesh of a part without bones: the same shape with stains, veins and grain. Each one hangs on the
-- mesh it covers, so it goes along when a leg bends or a piece turns. A place that has no finer model shows the plain one.
function FullSkin.lay(block: BasePart, skin: Model): Cover
	local cover: Cover = { skin = skin, under = {}, over = {} }
	local models = ReplicatedStorage:FindFirstChild("PartModels")
	local id = if FullSkin.isLeft(block, skin) then `{block.Name}Left` else block.Name
	local full, plain = templateOf(id), models and models:FindFirstChild(id)
	local fullRoot = full and full.PrimaryPart
	local plainRoot = if plain and plain:IsA("Model") then plain.PrimaryPart else nil
	if not full or not fullRoot or not plain or not plain:IsA("Model") or not plainRoot then
		return cover
	end
	local own, built = meshesOf(skin), meshesOf(plain)
	for name, fine in meshesOf(full) do
		local under, like = own[name], built[name]
		if not under or not like then
			continue
		end
		local made = fine:Clone()
		for _, item in made:GetDescendants() do
			if item:IsA("JointInstance") or item:IsA("WeldConstraint") then
				item:Destroy()
			end
		end
		-- The two models were built around the same middle, but their meshes can have different ones.
		local place = plainRoot.CFrame:ToObjectSpace(like.CFrame)
		local off = place:ToObjectSpace(fullRoot.CFrame:ToObjectSpace(fine.CFrame))
		made.Color, made.Material, made.MaterialVariant = under.Color, under.Material, under.MaterialVariant
		made.CastShadow = under.CastShadow
		made.Anchored, made.Massless = false, true
		made.CanCollide, made.CanTouch, made.CanQuery = false, false, false
		made.CFrame = under.CFrame * off
		local joint = Instance.new("Weld")
		joint.Name, joint.Part0, joint.Part1, joint.C0 = "Cover", under, made, off
		joint.Parent = made
		made.Parent = under.Parent
		cover.under[under] = under.Transparency
		under.Transparency = 1
		table.insert(cover.over, made)
	end
	return cover
end

function FullSkin.take(cover: Cover)
	if cover.skin.Name == "FullSkin" then
		cover.skin:Destroy()
	end
	for _, item in cover.over do
		item:Destroy()
	end
	for item, clear in cover.under do
		item.Transparency = clear
	end
end

return FullSkin
