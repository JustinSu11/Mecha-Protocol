-- A body part whose mesh fills its block is one moving block, not a hidden block with a model on top. That is what
-- keeps 32 mechs of 400 parts at 60 frames per second.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Enum, Instance, Vector3 = roblox.CFrame, roblox.Enum, roblox.Instance, roblox.Vector3
roblox.implementMethod("Model", "PivotTo", function(model, to)
	local from = model.PrimaryPart.CFrame
	for _, item in model:GetDescendants() do
		if item:IsA("BasePart") then
			item.CFrame = to * from:ToObjectSpace(item.CFrame)
		end
	end
end)

local models = Instance.new("Folder")
local function modelOf(id: string, meshes: { [string]: { size: any, at: any } }, fidelity: any)
	local model = Instance.new("Model")
	model.Name = id
	local root = Instance.new("Part")
	root.Name = "Root"
	root.CFrame = CFrame.new()
	root.Parent = model
	model.PrimaryPart = root
	for channel, mesh in meshes do
		local folder = Instance.new("Folder")
		folder.Name = channel
		folder.Parent = model
		local part = Instance.new("MeshPart")
		part.Name = `Body_{channel}`
		part.CollisionFidelity = fidelity
		part.Size = mesh.size
		part.CFrame = CFrame.new(mesh.at)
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
						FindFirstChild = function()
							return models
						end,
						IsClient = function()
							return false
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
local PartBlock = load("src/shared/PartBlock")

local function partsIn(block: any): number
	local count = 1
	for _, item in block:GetDescendants() do
		if item:IsA("BasePart") then
			count += 1
		end
	end
	return count
end

local BOX, HULL = Enum.CollisionFidelity.Box, Enum.CollisionFidelity.Hull
local zero, frame = Vector3.zero, CFrame.new(40, 25, -10) * CFrame.Angles(0, math.rad(90), 0)
local cube = Vector3.new(10, 10, 10)

-- A shape with one mesh is one block, exactly in its cell.
modelOf("JunkSlope", { Primary = { size = cube * 0.99, at = zero } }, BOX)
local slope = PartBlock.create("JunkSlope", 7, frame)
assert(partsIn(slope) == 1, `A shape is {partsIn(slope)} parts`)
assert(slope.Name == "JunkSlope" and slope:GetAttribute("Index") == 7, "It keeps its name and place")
assert(slope.Size == cube, "It fills its cell to the edge")
assert((slope.CFrame.Position - frame.Position).Magnitude < 1e-3, "It is where it was put")
assert(slope.CanQuery and slope.CanCollide and not slope.Anchored, "It can be hit and moves along")
assert(not slope:FindFirstChildWhichIsA("WeldConstraint", true), "No weld to the model's root is left")

-- With more meshes, the fullest is the block and the others hang on it at the right spot.
modelOf("JunkHollowCorner", {
	Primary = { size = Vector3.new(9, 9, 9), at = zero },
	Accent = { size = Vector3.new(9.9, 9.9, 9.9), at = zero },
	Glow = { size = Vector3.new(2, 2, 2), at = Vector3.new(4.95, 0, 0) },
}, BOX)
local coat = { 1, 2, 3, 4 }
local body = PartBlock.create("JunkHollowCorner", 2, frame, coat)
assert(partsIn(body) == 3, `A body block is {partsIn(body)} parts, one for each mesh`)
local Paint = load("src/shared/Paint")
for channel, name in Paint.CHANNELS do
	if name == "Accent" then
		local rgb = Paint.palette[coat[channel]].rgb
		assert(math.abs(body.Color.R * 255 - rgb[1]) < 1, "The block has the color of its own channel")
	end
end
local glow = body.Skin.Glow:FindFirstChildWhichIsA("BasePart")
local at = frame:PointToObjectSpace(glow.CFrame.Position)
assert((at - Vector3.new(5, 0, 0)).Magnitude < 0.01, "The pieces grow along with the block")
assert(glow.Hold.Part0 == body and not glow.CanQuery, "Only the block gets hit")

-- A mesh that doesn't fill its block, sits off its middle or isn't hit as a box can't be the block.
modelOf("JunkCorner", { Primary = { size = Vector3.new(10, 6, 10), at = zero } }, BOX)
modelOf("JunkPyramid", { Primary = { size = cube, at = Vector3.new(0, 1, 0) } }, BOX)
modelOf("JunkInnerCorner", { Primary = { size = cube, at = zero } }, HULL)
for _, id in { "JunkCorner", "JunkPyramid", "JunkInnerCorner" } do
	local block = PartBlock.create(id, 1, frame)
	assert(block.ClassName == "Part" and block.Size == cube and block.Transparency == 1, `{id} keeps its hidden block`)
	assert(partsIn(block) == 2, `{id} is its hidden block and its one mesh, and nothing else`)
	local piece = block.Skin.Primary:FindFirstChildWhichIsA("BasePart")
	assert(piece.Hold.Part0 == block and piece.Size ~= Vector3.zero, `The model of {id} hangs on its block`)
end

-- Guns turn on their joint, so theirs stays however full it is.
local Parts = load("src/shared/Parts")
local size = Parts.list.JunkCannon.size
modelOf("JunkCannon", { Primary = { size = Vector3.new(size[1], size[2], size[3]), at = zero } }, BOX)
assert(PartBlock.create("JunkCannon", 1, frame):FindFirstChild("SkinJoint"), "A gun keeps its joint")

-- Which side of the mech a gun is on goes by the mech, not by the way the mech faces when a repair puts the gun back.
-- A gun that points up on the left takes the mirrored model, turned half around, so it mirrors the one on the right.
modelOf("JunkCannonLeft", { Primary = { size = Vector3.new(size[1], size[2], size[3]), at = zero } }, BOX)
-- On the left side of a block its right side points to the left, and a quarter turn puts its barrel up.
local upright = CFrame.fromMatrix(zero, -Vector3.xAxis, Vector3.zAxis, -Vector3.yAxis)
for _, heading in { 0, 90, 180, 270 } do
	local mech = CFrame.new(300, 20, -40) * CFrame.Angles(0, math.rad(heading), 0)
	local left = PartBlock.create("JunkCannon", 1, mech * upright, nil, nil, mech)
	assert(left:GetAttribute("Roll") == 180, `Facing {heading} degrees, the left gun isn't mirrored`)
	local right = CFrame.fromMatrix(zero, Vector3.xAxis, -Vector3.zAxis, -Vector3.yAxis)
	local other = PartBlock.create("JunkCannon", 2, mech * right, nil, nil, mech)
	assert(other:GetAttribute("Roll") == nil, `Facing {heading} degrees, the right gun is mirrored`)
end

-- Cubes and big cubes have no model, so that they can be joined into fewer blocks. Each shows the pattern of its kind.
modelOf("JunkFrame", { Primary = { size = Vector3.new(20, 20, 20), at = zero } }, BOX)
local heavy = PartBlock.create("HeavyJunkFrame", 1, frame)
assert(partsIn(heavy) == 1 and heavy.ClassName == "Part", "A big cube still has the model of a look")
assert(heavy.MaterialVariant == "HeavyBlock", "A heavy block has no pattern")
assert(PartBlock.create("JunkFrame", 1, frame).MaterialVariant == "MediumBlock", "A big medium cube has no lines")
-- Justin approved a medium body with a line around each cell.
assert(PartBlock.create("JunkCube", 1, frame).MaterialVariant == "MediumBlock", "A medium cube has no lines")
-- A tile covers one cell from edge to edge. Roblox starts them in the middle of a mesh, so one of a single cell needs the
-- pattern that is moved by half a tile, and one of two cells doesn't.
local light = PartBlock.create("LightJunkSlope", 1, frame)
assert(
	light.ClassName == "MeshPart" and light.MaterialVariant == "LightBlockHalf",
	"The tiles of a light slope are off"
)
print("ok: a shape is one moving block, and a body block one for each mesh")
