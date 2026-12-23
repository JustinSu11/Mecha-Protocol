-- A leg bends where the model it wears has its joints, also when the part borrows that model from another one.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Instance, Vector3 = roblox.CFrame, roblox.Instance, roblox.Vector3

local models = Instance.new("Folder")
-- A skating leg's model with one mesh in each piece. `name` is what PartModels calls it.
local function modelOf(name: string)
	local model = Instance.new("Model")
	model.Name = name
	local root = Instance.new("Part")
	root.Name = "Root"
	root.CFrame = CFrame.new()
	root.Parent = model
	model.PrimaryPart = root
	local folder = Instance.new("Folder")
	folder.Name = "Primary"
	folder.Parent = model
	for piece, height in { Thigh = 12, Shin = -6, Foot = -19 } do
		local part = Instance.new("MeshPart")
		part.Name = `Body_Primary.{piece}`
		part.Size = Vector3.new(6, 6, 6)
		part.CFrame = CFrame.new(0, height, 0)
		-- Lune keeps the two apart.
		part.Position = Vector3.new(0, height, 0)
		part.Parent = folder
		local weld = Instance.new("WeldConstraint")
		weld.Part0, weld.Part1 = root, part
		weld.Parent = part
	end
	model.Parent = models
end

local loaded: { [string]: any } = {}
local function load(path: string): any
	if loaded[path] == nil then
		local environment = {
			game = {
				GetService = function()
					return {
						FindFirstChild = function(_, name: string)
							return if name == "PartModels" then models else models:FindFirstChild(name)
						end,
						IsClient = function()
							return true
						end,
					}
				end,
			},
			require = function(module: string)
				return load(`src/shared/{string.sub(module, 3)}`)
			end,
		}
		for _, name in { "CFrame", "Vector3", "Color3", "Enum", "Instance" } do
			environment[name] = roblox[name]
		end
		loaded[path] = luau.load(fs.readFile(`{path}.luau`), {
			debugName = path,
			environment = setmetatable(environment, { __index = getfenv() }),
		})()
	end
	return loaded[path]
end
roblox.implementMethod("Model", "PivotTo", function(model, to)
	local from = model.PrimaryPart.CFrame
	for _, item in model:GetDescendants() do
		if item:IsA("BasePart") then
			item.CFrame = to * from:ToObjectSpace(item.CFrame)
		end
	end
end)
local PartBlock = load("src/shared/PartBlock")

local function bendsAt(id: string, knee: number, ankle: number)
	local block = PartBlock.create(id, 1, CFrame.new())
	local found, low = block:GetAttribute("Knee"), block:GetAttribute("Ankle")
	assert(math.abs(found - knee) < 1e-3, `{id} bends its knee at {found}, not {knee}`)
	assert(math.abs(low - ankle) < 1e-3, `{id} bends its ankle at {low}, not {ankle}`)
end

-- The joints that models/parts/JunkSkateLeg.py is built around: 2 studs above the middle and 14 below it.
modelOf("JunkSkateLeg")
bendsAt("JunkSkateLeg", 2, -14)
-- No model of its own yet, so it wears the Junk one and has to bend at that one's drums.
bendsAt("SalvageSkateLeg", 2, -14)

-- The builder shows a part's full model, which bends like its plain one. models/parts/CataclysmSkateLeg.py has these.
modelOf("CataclysmSkateLeg")
modelOf("CataclysmSkateLegFull")
bendsAt("CataclysmSkateLeg", 2.4, -14.6)
