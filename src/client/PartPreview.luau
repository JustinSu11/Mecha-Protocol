--!strict
-- Fills the shop's little 3D windows: one part or one crate, seen a little from above.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local PartBlock = require(Shared:WaitForChild("PartBlock"))
local Parts = require(Shared:WaitForChild("Parts"))

local PartPreview = {}

-- A narrow lens keeps a part's shape from bending at the edges.
local FIELD = 30
local TILT = math.rad(-18)
-- Hover pads are flat, and their blades only show from higher up.
local PAD_TILT = math.rad(-50)
-- Where a still preview looks from, in radians around the thing.
PartPreview.TURN = math.rad(35)

-- Points the window's camera at what it shows. `turn` is in radians around the middle.
function PartPreview.aim(view: ViewportFrame, turn: number)
	local model, camera = view:FindFirstChildOfClass("Model"), view.CurrentCamera
	if not model or not camera then
		return
	end
	local frame, size = model:GetBoundingBox()
	local distance = size.Magnitude / 2 / math.tan(math.rad(FIELD / 2)) * 1.05
	local shows = view:GetAttribute("Shows")
	local isPad = typeof(shows) == "string" and Parts.jobs[shows] == "HoverPad"
	local around = CFrame.Angles(0, turn, 0) * CFrame.Angles(if isPad then PAD_TILT else TILT, 0, 0)
	camera.CFrame = CFrame.new(frame.Position) * around * CFrame.new(0, 0, distance)
end

-- Takes out whatever the window shows. Its outline and labels stay.
function PartPreview.clear(view: ViewportFrame)
	for _, child in view:GetChildren() do
		if child:IsA("Model") or child:IsA("Camera") then
			child:Destroy()
		end
	end
	view:SetAttribute("Shows", nil)
end

-- `shows` is remembered, so asking for the same thing again costs nothing.
local function fill(view: ViewportFrame, shows: string, model: Model)
	PartPreview.clear(view)
	view:SetAttribute("Shows", shows)
	model.Parent = view
	local camera = Instance.new("Camera")
	camera.FieldOfView = FIELD
	camera.Parent = view
	view.CurrentCamera = camera
	PartPreview.aim(view, PartPreview.TURN)
end

-- Shows one part with its own model, or its plain block if it has none yet.
function PartPreview.part(view: ViewportFrame, id: string)
	if view:GetAttribute("Shows") == id or not Parts.list[id] then
		return
	end
	local model = Instance.new("Model")
	local block = PartBlock.create(id, 1, CFrame.identity)
	block.Anchored = true
	block.Parent = model
	fill(view, id, model)
end

-- Shows one crate. A crate without a model yet gets a plain steel box in its place.
function PartPreview.crate(view: ViewportFrame, id: string)
	if view:GetAttribute("Shows") == id then
		return
	end
	local models = ReplicatedStorage:FindFirstChild("CrateModels")
	local source = models and models:FindFirstChild(id)
	local model: Model
	if source and source:IsA("Model") then
		model = source:Clone()
	else
		model = Instance.new("Model")
		local box = Instance.new("Part")
		box.Size = Vector3.new(6, 4, 4)
		box.Color = Color3.fromRGB(104, 84, 64)
		box.Material = Enum.Material.DiamondPlate
		box.Anchored = true
		box.Parent = model
	end
	fill(view, id, model)
end

return PartPreview
