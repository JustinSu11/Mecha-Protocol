--!strict
-- The lifts that carry squads up into the arena. The map has one for each airlock, in SoloYard.SpawnPoints, with its
-- shaft in SoloYard.Arena.Shafts. They leave the map when the server starts, and come up somewhere else every match.
local Lifts = {}

-- The terrain a lift dug out where it stands, to put back when it goes.
type Hole = { corner: Vector3int16, ground: TerrainRegion }
-- `pieces` is everything in the lift, measured from the middle of its raised floor. `half` is half its size. `scrap` is
-- what was strewn over its opening, with the folder it goes back to. `frame` is the steel frame of the map that lies around it,
-- and `frameHome` is where that goes back to.
export type Lift = {
	model: Model,
	platform: BasePart,
	hatch: BasePart,
	pieces: { [BasePart]: CFrame },
	half: Vector3,
	hole: Hole?,
	scrap: { [BasePart]: Instance },
	frame: Model?,
	frameHome: CFrame,
}

-- A lift stands this far above the ground, so the ground doesn't flicker through its lid.
local ABOVE = 1
-- Terrain is made of cells this many studs wide. The hole for a shaft stays one cell inside the lid, so the lid hides
-- its edge.
local CELL = 4
-- Terrain rounds off the corners of a hole, and stuck through the walls of the shaft there. So this far below the ground, in
-- studs, the hole is this much wider on each side.
local CRUST, WIDER = 3 * CELL, 2 * CELL
-- The new arena has a steel frame with slabs of concrete on each place it marks for a lift, a model with this name and a number
-- (models/map/wrecks.py). Its pivot is the middle of the ground in it.
local FRAME = "^LiftFrame%d+$"

-- The small scrap that is strewn over the arena. Mechs drive through it, and lifts come up under it.
local litter: { BasePart } = {}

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

-- Whether the arena's ground is made of parts, with openings where the lifts stood on the map. In a map with a yard, or with an
-- arena beside the hangar, it is all terrain, without any holes to close. There the covers would show as white patches.
local function hasOpenings(yard: Model, arena: Instance): boolean
	return not yard:GetAttribute("HangarMiddle") and not arena:GetAttribute("Middle")
end

-- Takes the lifts off the map. Call once, after the map is complete.
function Lifts.take(yard: Model): { Lift }
	local points, arena, ground =
		yard:FindFirstChild("SpawnPoints"), yard:FindFirstChild("Arena"), yard:FindFirstChild("Foundations")
	local shafts = arena and arena:FindFirstChild("Shafts")
	assert(points and arena and shafts and ground, "The yard needs SpawnPoints, Arena.Shafts and Foundations")
	local isOpen = hasOpenings(yard, arena)
	local lifts: { Lift } = {}
	for _, model in points:GetChildren() do
		assert(model:IsA("Model"), `{model.Name} isn't a lift`)
		local platform, hatch = part(model, "Platform"), part(model, "Hatch")
		local frame = platform.CFrame * CFrame.new(0, platform.Size.Y / 2, 0)
		shaftUnder(shafts, platform).Parent = model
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
		if isOpen then
			fillHole(ground, frame, half)
		end
		model.Parent = nil
		-- See `keep`.
		model.ModelStreamingMode = Enum.ModelStreamingMode.PersistentPerPlayer
		table.insert(lifts, {
			model = model,
			platform = platform,
			hatch = hatch,
			pieces = pieces,
			half = half,
			hole = nil,
			scrap = {},
			frame = nil,
			frameHome = CFrame.identity,
		})
	end
	local dressing = arena:FindFirstChild("Dressing")
	for _, item in if dressing then dressing:GetDescendants() else {} do
		if item:IsA("BasePart") and not item.CanCollide and item.Transparency < 1 then
			table.insert(litter, item)
		end
	end
	return lifts
end

-- Takes away the scrap over the opening of a lift. It would hang in the air there once the lid is open.
local function clearOpening(lift: Lift, site: CFrame)
	for _, item in litter do
		local offset = site:PointToObjectSpace(item.Position)
		local reach = (lift.platform.Size.X + item.Size.Magnitude) / 2
		local folder = item.Parent
		if folder and math.max(math.abs(offset.X), math.abs(offset.Z)) < reach and math.abs(offset.Y) < lift.half.Y then
			lift.scrap[item] = folder
			item.Parent = nil
		end
	end
end

local function closestFrame(yard: Model, site: CFrame): Model?
	local arena = yard:FindFirstChild("Arena")
	local landmarks = arena and arena:FindFirstChild("Landmarks")
	local closest: Model? = nil
	local distance = math.huge
	for _, item in if landmarks then landmarks:GetChildren() else {} do
		if item:IsA("Model") and string.find(item.Name, FRAME) and not item:GetAttribute("Worn") then
			local far = (item:GetPivot().Position - site.Position).Magnitude
			if far < distance then
				closest, distance = item, far
			end
		end
	end
	return closest
end

-- Lays the closest frame around a lift. Most lifts come up on the level ground beside a marked place, not in the middle of it, and
-- the frame there lay across their platform.
local function wearFrame(yard: Model, lift: Lift, site: CFrame)
	local frame = closestFrame(yard, site)
	if frame then
		lift.frame, lift.frameHome = frame, frame:GetPivot()
		frame:SetAttribute("Worn", true)
		frame:PivotTo(site)
	end
end

-- Puts a lift in the arena with its lid closed and its floor raised. `site` is the ground it stands on.
function Lifts.place(yard: Model, lift: Lift, site: CFrame)
	local points = yard:FindFirstChild("SpawnPoints")
	assert(points, "Missing SoloYard.SpawnPoints")
	assert(not lift.hole, "The lift already stands in the arena")
	-- The arena's ground is terrain, which fills the shaft. Dig it out, and keep what was there.
	local terrain = workspace.Terrain
	local half = lift.half
	local reach = math.sqrt((half.X + WIDER) ^ 2 + (half.Z + WIDER) ^ 2)
	local at = site.Position
	local corner = Vector3int16.new(
		math.floor((at.X - reach) / CELL),
		math.floor((at.Y - half.Y) / CELL),
		math.floor((at.Z - reach) / CELL)
	)
	local far = Vector3int16.new(
		math.ceil((at.X + reach) / CELL),
		math.ceil((at.Y + CELL * 2) / CELL),
		math.ceil((at.Z + reach) / CELL)
	)
	lift.hole = { corner = corner, ground = terrain:CopyRegion(Region3int16.new(corner, far)) }
	-- The two blocks share one layer of cells and no more: digging takes long, about 40 ms for a shaft of 360 by 360 by 352.
	terrain:FillBlock(
		site * CFrame.new(0, (CELL - CRUST) / 2, 0),
		Vector3.new(half.X * 2 - CELL, CRUST + CELL * 3, half.Z * 2 - CELL),
		Enum.Material.Air
	)
	terrain:FillBlock(
		site * CFrame.new(0, (-CRUST - half.Y) / 2, 0),
		Vector3.new(half.X * 2 - CELL + WIDER * 2, half.Y - CRUST, half.Z * 2 - CELL + WIDER * 2),
		Enum.Material.Air
	)
	clearOpening(lift, site)
	wearFrame(yard, lift, site)
	for piece, offset in lift.pieces do
		piece.CFrame = site * CFrame.new(0, ABOVE, 0) * offset
	end
	lift.platform:SetAttribute("Home", lift.platform.CFrame)
	lift.hatch:SetAttribute("Home", lift.hatch.CFrame)
	lift.model.Parent = points
end

-- Keeps a lift on a rider's device until it goes. The arena is 16,200 studs from the hangar, and after such a jump Roblox can
-- leave out what is there for good. Danny hung over the open shaft for whole matches on 2026-12-28, without a platform.
function Lifts.keep(lift: Lift, rider: Player)
	lift.model:AddPersistentPlayer(rider)
end

function Lifts.remove(lift: Lift)
	for _, rider in lift.model:GetPersistentPlayers() do
		if rider:IsA("Player") then
			lift.model:RemovePersistentPlayer(rider)
		end
	end
	lift.model.Parent = nil
	local hole = lift.hole
	if hole then
		workspace.Terrain:PasteRegion(hole.ground, hole.corner, true)
		lift.hole = nil
	end
	for item, folder in lift.scrap do
		item.Parent = folder
	end
	table.clear(lift.scrap)
	local frame = lift.frame
	if frame then
		frame:PivotTo(lift.frameHome)
		frame:SetAttribute("Worn", nil)
		lift.frame = nil
	end
end

return Lifts
