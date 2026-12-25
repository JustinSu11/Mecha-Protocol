--!strict
-- Fills the shop's little 3D windows: one part or one crate, seen a little from above.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local PartBlock = require(Shared:WaitForChild("PartBlock"))
local Parts = require(Shared:WaitForChild("Parts"))
local BuildRules = require(Shared:WaitForChild("BuildRules"))
local MechLayout = require(Shared:WaitForChild("MechLayout"))
local ViewFit = require(Shared:WaitForChild("ViewFit"))

local Pictures = require(script.Parent:WaitForChild("Pictures"))

local PartPreview = {}

-- A narrow lens keeps a part's shape from bending at the edges.
local FIELD = 30
local TILT = math.rad(-18)
-- The hexagon under a part: how wide and how thick it is for the part's own width.
local PAD_WIDE, PAD_THICK = 1.3, 0.05
-- Rotors and wings are flat, and only show their shape from higher up.
local PAD_TILT = math.rad(-50)
local FLAT: { [string]: boolean } = { Rotor = true, Wing = true }
-- Where a still preview looks from, in radians around the thing.
PartPreview.TURN = math.rad(35)

-- How far round the camera of each window stands, so a window that changes its shape keeps its view.
local turns: { [ViewportFrame]: number } = {}

-- Points the window's camera at what it shows. `turn` is in radians around the middle.
function PartPreview.aim(view: ViewportFrame, turn: number)
	local model, camera = view:FindFirstChildOfClass("Model"), view.CurrentCamera
	if not model or not camera then
		return
	end
	local frame, size = model:GetBoundingBox()
	turns[view] = turn
	local room = view.AbsoluteSize
	-- A window that isn't laid out yet has no shape. A shop card cuts off the sides of a window wider than itself.
	local seen = room.X / math.max(view.Size.X.Scale, 1)
	local aspect = if room.X > 0 and room.Y > 0 then seen / room.Y else 1
	local distance = if view:GetAttribute("IsMech")
		then ViewFit.distance(size, TILT, math.rad(FIELD), aspect)
		else ViewFit.around(size, math.rad(FIELD), aspect)
	local shows = view:GetAttribute("Shows")
	local isPad = typeof(shows) == "string" and FLAT[Parts.jobs[shows]] == true
	local around = CFrame.Angles(0, turn, 0) * CFrame.Angles(if isPad then PAD_TILT else TILT, 0, 0)
	camera.CFrame = CFrame.new(frame.Position) * around * CFrame.new(0, 0, distance)
end

-- How much bigger than its frame the window of a part can be, up to `most`, without cutting off its top or bottom.
function PartPreview.grow(id: string, most: number): number
	local size = Parts.list[id].size
	return ViewFit.grow({ X = size[1], Y = size[2], Z = size[3] }, TILT, math.rad(FIELD), most)
end

-- Takes out whatever the window shows. Its outline and labels stay.
function PartPreview.clear(view: ViewportFrame)
	Pictures.done(view)
	for _, child in view:GetChildren() do
		if child:IsA("Model") or child:IsA("Camera") or child.Name == "CrateAura" or child.Name == "Pad" then
			child:Destroy()
		end
	end
	view:SetAttribute("Shows", nil)
	view:SetAttribute("IsMech", nil)
end

-- `shows` is remembered, so asking for the same thing again costs nothing.
function PartPreview.put(view: ViewportFrame, shows: string, model: Model)
	PartPreview.clear(view)
	view:SetAttribute("Shows", shows)
	model.Parent = view
	local camera = Instance.new("Camera")
	camera.FieldOfView = FIELD
	camera.Parent = view
	view.CurrentCamera = camera
	PartPreview.aim(view, PartPreview.TURN)
	-- A card gets its size after its picture, and turning the device changes it.
	local resized = view:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		PartPreview.aim(view, turns[view] or PartPreview.TURN)
	end)
	camera.Destroying:Once(function()
		resized:Disconnect()
		turns[view] = nil
	end)
	Pictures.show(view, model)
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
	PartPreview.put(view, id, model)
end

-- A whole mech to put into a window. Only call it with a build that has no MechLayout.problems. With `atOnce`, it makes
-- that many parts and waits for the next frame, so a big mech doesn't stop the game for a moment.
function PartPreview.mech(build: BuildRules.Build, atOnce: number?): Model
	local model = Instance.new("Model")
	for index, spot in MechLayout.place(build) do
		local placed = build[index]
		local block = PartBlock.create(placed.id, index, PartBlock.frame(spot), placed.paint, placed.finish)
		block.Anchored = true
		block.Parent = model
		if atOnce and index % atOnce == 0 then
			task.wait()
		end
	end
	return model
end

-- Puts a whole mech into the window. Its room can be much narrower than a part's, between two panels.
function PartPreview.putMech(view: ViewportFrame, shows: string, model: Model)
	PartPreview.put(view, shows, model)
	view:SetAttribute("IsMech", true)
	PartPreview.aim(view, PartPreview.TURN)
end

-- Shows a whole mech. `shows` names it, so the same mech isn't built twice.
function PartPreview.build(view: ViewportFrame, shows: string, build: BuildRules.Build)
	if view:GetAttribute("Shows") ~= shows then
		PartPreview.putMech(view, shows, PartPreview.mech(build))
	end
end

-- Puts a lit hexagon in `color` under the part the window shows. Three bars across each other make the hexagon.
function PartPreview.pad(view: ViewportFrame, color: Color3)
	local model, old = view:FindFirstChildOfClass("Model"), view:FindFirstChild("Pad")
	if old then
		old:Destroy()
	end
	if not model then
		return
	end
	local frame, size = model:GetBoundingBox()
	local wide = math.max(size.X, size.Z) * PAD_WIDE
	local thick = wide * PAD_THICK
	local pad = Instance.new("Folder")
	pad.Name = "Pad"
	local top = frame.Position - Vector3.yAxis * (size.Y / 2 + thick)
	-- A dark plate on a bigger glowing one, so the color shows as a rim.
	for layer, look in { { share = 1, color = color }, { share = 0.84, color = color:Lerp(Color3.new(), 0.75) } } do
		for at = 0, 2 do
			local bar = Instance.new("Part")
			bar.Anchored = true
			bar.Material = Enum.Material.Neon
			bar.Color = look.color
			bar.Size = Vector3.new(wide / math.sqrt(3), thick, wide) * Vector3.new(look.share, 1, look.share)
			bar.CFrame = CFrame.new(top + Vector3.yAxis * thick * 0.4 * (layer - 1))
				* CFrame.Angles(0, at * math.pi / 3, 0)
			bar.Parent = pad
		end
	end
	pad.Parent = view
end

-- The shop and reward cards use the very same geometry as the opening scene.
local Aura = require(script.Parent:WaitForChild("CrateAura"))
local Cases = require(script.Parent:WaitForChild("CrateModels"))

-- Shows `count` crates as a pile: one on two on three, and so on. A row that isn't full is the top one.
function PartPreview.crates(view: ViewportFrame, id: string, count: number)
	local shows = `{id} x{count}`
	if view:GetAttribute("Shows") == shows then
		return
	end
	local pile = Instance.new("Model")
	local wide = 1
	while wide * (wide + 1) / 2 < count do
		wide += 1
	end
	local left, height = count, 0
	for row = wide, 1, -1 do
		local inRow = math.min(row, left)
		for at = 1, inRow do
			local crate = Cases.create(id)
			local size = crate:GetExtentsSize()
			crate:PivotTo(crate:GetPivot() + Vector3.new((at - (inRow + 1) / 2) * size.X * 1.04, height * size.Y, 0))
			crate.Parent = pile
		end
		left -= inRow
		height += 1
	end
	PartPreview.put(view, shows, pile)
end

function PartPreview.crate(view: ViewportFrame, id: string)
	if view:GetAttribute("Shows") == id then
		return
	end
	local model = Cases.create(id)
	PartPreview.put(view, id, model)
	Aura.preview(view, id)
end
return PartPreview
