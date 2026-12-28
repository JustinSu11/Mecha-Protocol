--!strict
-- Once the lid of a lift has slid away, nothing but its floor is left between the mech in the shaft and the sky. On
-- 2026-12-24 a black sheet still lay in the opening, from when the ground wasn't cut open yet. It hid the rider's own mech
-- until it came through. Terrain also stuck through a corner of the shaft's walls then, and scrap that was strewn there
-- hung in the air over the open shaft.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

roblox.implementMethod("Model", "GetBoundingBox", function(model: any)
	return model:FindFirstChildWhichIsA("BasePart").CFrame, Vector3.zero
end)

local pivots: { [any]: any } = {}
roblox.implementMethod("Model", "GetPivot", function(model: any)
	return pivots[model]
end)
roblox.implementMethod("Model", "PivotTo", function(model: any, to: any)
	pivots[model] = to
end)

-- The players on whose devices a model stays, however far away it is.
local keepers: { [any]: { any } } = {}
roblox.implementMethod("Model", "AddPersistentPlayer", function(model: any, player: any)
	assert(model.ModelStreamingMode == roblox.Enum.ModelStreamingMode.PersistentPerPlayer, "Roblox ignores this player")
	keepers[model] = keepers[model] or {}
	table.insert(keepers[model], player)
end)
roblox.implementMethod("Model", "GetPersistentPlayers", function(model: any)
	return table.clone(keepers[model] or {})
end)
roblox.implementMethod("Model", "RemovePersistentPlayer", function(model: any, player: any)
	table.remove(keepers[model], table.find(keepers[model], player))
end)

type Hole = { frame: any, size: any }
local holes: { Hole } = {}
local kept: any = nil
local Lifts = luau.load(fs.readFile("src/server/Lifts.luau"), {
	debugName = "Lifts",
	environment = {
		workspace = {
			Raycast = function() end,
			Terrain = {
				CopyRegion = function(_, region)
					kept = region
					return region
				end,
				PasteRegion = function() end,
				FillBlock = function(_, frame, size, material)
					assert(material == roblox.Enum.Material.Air, "A lift fills the ground instead of digging")
					table.insert(holes, { frame = frame, size = size })
				end,
			},
		},
		RaycastParams = {
			new = function()
				return {}
			end,
		},
		Vector3int16 = roblox.Vector3int16,
		Region3int16 = roblox.Region3int16,
		Vector3 = Vector3,
		CFrame = CFrame,
		Instance = roblox.Instance,
		Color3 = roblox.Color3,
		Enum = roblox.Enum,
	},
})() :: any

local function add(parent: any, name: string, class: string?): any
	local item = roblox.Instance.new((class or "Model") :: any)
	item.Name = name
	item.Parent = parent
	return item
end

-- A lift and its shaft with the sizes they have in the map, measured from the top of the raised floor.
local yard = add(nil, "SoloYard")
local lift = add(add(yard, "SpawnPoints", "Folder"), "Spawn01")
local shaft = add(add(add(yard, "Arena", "Folder"), "Shafts", "Folder"), "Well01")
add(yard, "Foundations", "Folder")
local onMap = CFrame.new(2700, 0, 0)
local function piece(parent: any, name: string, size: any, offset: any)
	local item = add(parent, name, "Part")
	item.Anchored = true
	item.Size = size
	item.CFrame = onMap * CFrame.new(offset)
	-- Lune doesn't work it out from the CFrame.
	item.Position = item.CFrame.Position
end
piece(lift, "Platform", Vector3.new(152, 6, 152), Vector3.new(0, -3, 0))
piece(lift, "Hatch", Vector3.new(152, 4, 152), Vector3.new(0, -1.9, 0))
piece(shaft, "Abyss", Vector3.new(162, 8, 162), Vector3.new(0, -224, 0))
for _, side in { -1, 1 } do
	piece(shaft, "Liner", Vector3.new(7, 224, 165), Vector3.new(80 * side, -112, 0))
	piece(shaft, "Liner", Vector3.new(154, 224, 7), Vector3.new(0, -112, 80 * side))
	piece(shaft, "Flange", Vector3.new(11, 3, 164), Vector3.new(82 * side, -1.4, 0))
	piece(shaft, "Flange", Vector3.new(164, 3, 11), Vector3.new(0, -1.4, 82 * side))
end

-- Scrap in the arena, measured from the place where the lift comes up.
local site = CFrame.new(300, 40, -500) * CFrame.Angles(0, 0.6, 0)
local dressing = add(yard:FindFirstChild("Arena"), "Dressing", "Folder")
local function strew(name: string, offset: any, size: any): any
	local item = add(dressing, name, "Part")
	item.Size, item.CanCollide, item.CanQuery = size, false, false
	item.CFrame = site * CFrame.new(offset)
	item.Position = item.CFrame.Position
	return item
end
local SHEET = Vector3.new(40, 12, 24)
local inOpening = strew("SheetA", Vector3.new(-50, 2, 30), SHEET)
-- Its middle is beside the lift, but it reaches over the opening.
local overEdge = strew("Girder", Vector3.new(90, 2, 0), SHEET)
local beside = strew("Tire", Vector3.new(130, 2, 0), SHEET)
local above = strew("Barrel", Vector3.new(0, 400, 0), SHEET)

-- The new arena has a steel frame on each place it marks for a lift. This lift comes up 200 studs beside the first one, as 7 of
-- 9 did in Studio on 2026-12-25, and the frame lay across its platform.
local landmarks = add(yard:FindFirstChild("Arena"), "Landmarks", "Folder")
local function stand(name: string, at: any): any
	local item = add(landmarks, name)
	item:PivotTo(at)
	return item
end
local besideLift = site * CFrame.new(200, 0, 0) * CFrame.Angles(0, 0.3, 0)
local farAway = CFrame.new(1700, 20, -500)
local otherFrame, itsFrame = stand("LiftFrame2", farAway), stand("LiftFrame1", besideLift)
local rock = stand("Rock3", site)

local lifts = Lifts.take(yard)
assert(#lifts == 1, "The lift was not taken off the map")
Lifts.place(yard, lifts[1], site)
assert(not inOpening.Parent and not overEdge.Parent, "Scrap hangs in the air over the opening of a lift")
assert(beside.Parent == dressing and above.Parent == dressing, "A lift takes scrap away that isn't in its way")

assert(itsFrame:GetPivot() == site, "The frame beside a lift lies across its platform")
assert(otherFrame:GetPivot() == farAway, "A lift takes more than one frame")

-- A floor 192 studs down with a mech on it has to come up through here.
local WAY_HALF, WAY_LOW = 74, -190
local parts = 0
for _, item in lift:GetDescendants() do
	if item:IsA("BasePart") and item.Name ~= "Platform" and item.Name ~= "Hatch" then
		parts += 1
		local offset = site:ToObjectSpace(item.CFrame).Position
		local isOver = math.abs(offset.X) - item.Size.X / 2 < WAY_HALF
			and math.abs(offset.Z) - item.Size.Z / 2 < WAY_HALF
		local isAcross = isOver and offset.Y + item.Size.Y / 2 > WAY_LOW
		assert(not isAcross, `{item.Name} lies across the opening of a lift, {offset.Y} studs from the ground`)
	end
end
assert(parts == 9, "The shaft didn't come along with its lift")

-- Whether a point, measured from the middle of the opening, is dug out.
local function isDug(point: any): boolean
	for _, hole in holes do
		local offset = hole.frame:PointToObjectSpace(site * point)
		local half = hole.size / 2
		if math.abs(offset.X) <= half.X and math.abs(offset.Y) <= half.Y and math.abs(offset.Z) <= half.Z then
			return true
		end
	end
	return false
end

-- The whole shaft is dug out, and in the corners of its walls, 83.5 from the middle, there is more room than terrain
-- rounds off.
for depth = -227, 0 do
	assert(isDug(Vector3.new(83.5, depth, 83.5)), `The shaft is in the ground at {depth}`)
end
for depth = -227, -13 do
	assert(isDug(Vector3.new(92, depth, 92)), `The corner of the shaft has no room at {depth}`)
end
-- At the surface the edge of the hole stays under the flange, which is 87.5 from the middle, and so does what is walked on.
for depth = -11, 0 do
	assert(not isDug(Vector3.new(87, depth, 0)), `The hole shows beside the lift at {depth}`)
end

-- Everything that gets dug out is kept, so it can be put back.
for _, hole in holes do
	for _, x in { -0.5, 0.5 } do
		for _, y in { -0.5, 0.5 } do
			for _, z in { -0.5, 0.5 } do
				local at = (hole.frame * (hole.size * Vector3.new(x, y, z))) / 4
				local low, high = kept.Min, kept.Max
				local isKept = at.X >= low.X
					and at.X <= high.X
					and at.Y >= low.Y
					and at.Y <= high.Y
					and at.Z >= low.Z
					and at.Z <= high.Z
				assert(isKept, `The ground at {at * 4} is dug out but not kept`)
			end
		end
	end
end

-- Two riders have it on their devices until it goes, or they would keep every lift they ever rode on.
local rider, other = roblox.Instance.new("Player"), roblox.Instance.new("Player")
Lifts.keep(lifts[1], rider)
Lifts.keep(lifts[1], other)
assert(#lifts[1].model:GetPersistentPlayers() == 2, "A rider's device can leave out the lift")
Lifts.remove(lifts[1])
assert(#lifts[1].model:GetPersistentPlayers() == 0, "A lift that is gone stays with its riders")
assert(inOpening.Parent == dressing and overEdge.Parent == dressing, "The scrap doesn't come back when the lift goes")
assert(itsFrame:GetPivot() == besideLift, "The frame doesn't go back to its place when the lift goes")
assert(rock:GetPivot() == site, "A lift takes a rock along")

-- Two lifts never get the same frame, also when both are closest to it.
local second = table.clone(lifts[1])
second.scrap = {}
Lifts.place(yard, lifts[1], site)
Lifts.place(yard, second, site * CFrame.new(400, 0, 0))
assert(itsFrame:GetPivot() == site, "A second lift takes the frame of the first one")
assert(otherFrame:GetPivot() == site * CFrame.new(400, 0, 0), "A second lift gets no frame")

print("ok: a lift's opening is free, its frame lies around it, and its shaft stands clear of the ground")
