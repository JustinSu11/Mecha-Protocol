--!strict
-- The lifts that carry squads up into the arena. The map has one for each airlock, in SoloYard.SpawnPoints, with its
-- shaft in SoloYard.Arena.Shafts. They leave the map when the server starts, and come up somewhere else every match.
local Lifts = {}

-- `pieces` is everything in the lift, measured from the middle of its raised floor. `half` is half its size.
export type Lift = { model: Model, platform: BasePart, hatch: BasePart, pieces: { [BasePart]: CFrame }, half: Vector3 }

-- A lift stands this far above the ground, so the ground doesn't flicker through its lid.
local ABOVE = 1

local function part(parent: Instance, name: string): BasePart
	local found = parent:FindFirstChild(name)
	assert(found and found:IsA("BasePart") and found.Anchored, `Missing anchored {parent.Name}.{name}`)
	return found
end

-- The shaft that belongs to a lift is the one right under it.
local function shaftUnder(shafts: Instance, platform: BasePart): Model
	for _, shaft in shafts:GetChildren() do
		if shaft:IsA("Model") then
			local offset = shaft:GetBoundingBox().Position - platform.Position
			if Vector3.new(offset.X, 0, offset.Z).Magnitude < 20 then
				return shaft
			end
		end
	end
	error(`No shaft under {platform:GetFullName()}`)
end

-- A black sheet under the lid. The ground isn't cut open, so this is what others see when the lid slides away.
local function addShade(model: Model, hatch: BasePart, frame: CFrame)
	local shade = Instance.new("Part")
	shade.Name = "Shade"
	shade.Size = Vector3.new(hatch.Size.X, 0.1, hatch.Size.Z)
	shade.CFrame = frame * CFrame.new(0, 0.1 - ABOVE, 0)
	shade.Color = Color3.new()
	shade.Material = Enum.Material.SmoothPlastic
	shade.Anchored = true
	shade.CanCollide = false
	shade.CanQuery = false
	shade.CanTouch = false
	shade.CastShadow = false
	shade.Parent = model
end

-- Closes the hole in the ground where the lift stood on the map, with the same kind of ground as around it.
local function fillHole(ground: Instance, frame: CFrame, half: Vector3)
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	rays.FilterDescendantsInstances = { ground }
	local beside = frame * Vector3.new(half.X + 15, 50, 0)
	local hit = workspace:Raycast(beside, Vector3.yAxis * -100, rays)
	local cover = Instance.new("Part")
	cover.Name = "LiftCover"
	-- A hair lower than the ground it overlaps.
	cover.Size = Vector3.new(half.X * 2 + 6, 8, half.Z * 2 + 6)
	cover.CFrame = frame * CFrame.new(0, -4.05, 0)
	cover.Anchored = true
	if hit and hit.Instance:IsA("BasePart") then
		cover.Color = hit.Instance.Color
		cover.Material = hit.Instance.Material
		cover.MaterialVariant = hit.Instance.MaterialVariant
		cover.CollisionGroup = hit.Instance.CollisionGroup
	end
	cover.Parent = ground
end

-- Takes the lifts off the map. Call once, after the map is complete.
function Lifts.take(yard: Model): { Lift }
	local points, arena, ground =
		yard:FindFirstChild("SpawnPoints"), yard:FindFirstChild("Arena"), yard:FindFirstChild("Foundations")
	local shafts = arena and arena:FindFirstChild("Shafts")
	assert(points and shafts and ground, "The yard needs SpawnPoints, Arena.Shafts and Foundations")
	local lifts: { Lift } = {}
	for _, model in points:GetChildren() do
		assert(model:IsA("Model"), `{model.Name} isn't a lift`)
		local platform, hatch = part(model, "Platform"), part(model, "Hatch")
		local frame = platform.CFrame * CFrame.new(0, platform.Size.Y / 2, 0)
		shaftUnder(shafts, platform).Parent = model
		addShade(model, hatch, frame)
		local pieces: { [BasePart]: CFrame } = {}
		local half = Vector3.zero
		for _, item in model:GetDescendants() do
			if item:IsA("BasePart") then
				local offset = frame:ToObjectSpace(item.CFrame)
				pieces[item] = offset
				local size = item.Size / 2
				local right, up, back = offset.XVector * size.X, offset.YVector * size.Y, offset.ZVector * size.Z
				half = half:Max(offset.Position:Abs() + right:Abs() + up:Abs() + back:Abs())
			end
		end
		fillHole(ground, frame, half)
		model.Parent = nil
		table.insert(lifts, { model = model, platform = platform, hatch = hatch, pieces = pieces, half = half })
	end
	return lifts
end

-- Puts a lift in the arena with its lid closed and its floor raised. `site` is the ground it stands on.
function Lifts.place(yard: Model, lift: Lift, site: CFrame)
	local points = yard:FindFirstChild("SpawnPoints")
	assert(points, "Missing SoloYard.SpawnPoints")
	for piece, offset in lift.pieces do
		piece.CFrame = site * CFrame.new(0, ABOVE, 0) * offset
	end
	lift.platform:SetAttribute("Home", lift.platform.CFrame)
	lift.hatch:SetAttribute("Home", lift.hatch.CFrame)
	lift.model.Parent = points
end

function Lifts.remove(lift: Lift)
	lift.model.Parent = nil
end

return Lifts
