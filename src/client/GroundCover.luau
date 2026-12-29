--!strict
-- Stands up tufts of dry grass, bushes and loose stones on the ground around the camera, and takes them away behind it. The
-- arena is 16,000 studs wide, so the few that the map itself has are lost on it, and the ground between them looked like bare
-- plastic. Looks only: nothing collides with them. Where they lie is in `Shared.GroundCover`, their models come from
-- models/map/wrecks.luau.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Rules = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GroundCover"))

local GroundCover = {}

-- Patches stand while the camera is this close, in studs, and go away this much farther out. From farther away a tuft is a few
-- pixels high, so hardly anybody sees it come. Every tuft keeps all its blades, so no more of them than that. Phones show fewer.
local NEAR, PHONE_NEAR, STAYS = 1200, 650, 170
-- The carpet of a meadow and the litter on open ground end here, and phones have none.
local MEADOW_NEAR = 1000
-- How many squares one frame may look at, and for how many seconds. Each costs up to ten rays, and one look at what stands
-- around it. How many patches one frame puts up or takes away is `Rules.AT_ONCE`.
local LOOKS, LOOK_TIME = 10, 0.001
-- The ground is looked for this far above and below the camera.
local ABOVE, BELOW = 1200, 4000
-- Steeper ground than this keeps no loose stones, as the upward part of its normal.
local LEVEL = 0.88
-- What drives on a road pressed it into these.
local ROADS = { [Enum.Material.Mud] = true, [Enum.Material.Salt] = true, [Enum.Material.Asphalt] = true }
-- Where plants stand close together, on maps with models for it.
local MEADOWS = { [Enum.Material.LeafyGrass] = true, [Enum.Material.Grass] = true }
-- The second ground and gravel (models/map/arena_ground.luau), where patches of plants are more common.
local EARTH = { [Enum.Material.Sandstone] = true, [Enum.Material.Cobblestone] = true }
-- Each place of the arena has one beam with this tag. Its ground is level, and much of it paved, this far around its middle.
local PLACE, PLACE_WIDE = "SiteBeam", 712
-- Plants move to the foot of what stands within this many studs, and stay this far from it. At a place they grow nowhere else, or
-- they would come out of the middle of a concrete slab.
local TO_FOOT, FROM_WALL = 75, 9
-- What starts higher over the ground than this has no foot there, such as the arm of a crane.
local LOW = 10
-- A new match has other places. Once the last of them is there for this many seconds, all plants find their spots again.
local SETTLED = 3
-- One group of trees for two of bushes, three of dry grass, and four of each kind that shows from afar (SCRUB in plants.py).
local OFTEN = { Grass = 3, Brush = 2, Scrub = 4 }
-- So many groups more in each patch of plants than the rules name, but not on a phone. Two or three alone were specks on bare ground, and
-- the light kinds pay for them: all plants around the camera together have a quarter more triangles than before.
local MORE = 2
-- The carpet of a meadow is made of the dry grass, so much larger and this much deeper in the ground: only its upper part, the
-- straw, is there in the color of the meadow.
local MEADOW_GROWN, MEADOW_LOW = 2.6, 0.35

local function flat(cell: Vector3): Vector3
	return Vector3.new(cell.X, 0, cell.Z)
end

local function floorUnder(at: Vector3, params: RaycastParams): RaycastResult?
	return workspace:Raycast(at + Vector3.yAxis * ABOVE, Vector3.yAxis * -(ABOVE + BELOW), params)
end

local function isOnLift(at: Vector3, reach: number): boolean
	for _, pad in CollectionService:GetTagged("LiftPad") do
		if pad:IsA("BasePart") then
			-- A lift is turned any way, and its pad with it.
			local off = pad.CFrame:PointToObjectSpace(at)
			if Rules.isOnLift(off.X, off.Z, reach) then
				return true
			end
		end
	end
	return false
end

-- The middles of the places that stand in the arena, and what the foot of a wall is looked for in.
local function findPlaces(): ({ Vector3 }, OverlapParams)
	local middles, solid = {}, {}
	for _, beam in CollectionService:GetTagged(PLACE) do
		local place = beam:FindFirstAncestorWhichIsA("Model")
		local layout = place and place.Parent
		if place and layout then
			table.insert(middles, place:GetPivot().Position)
			table.insert(solid, place)
			local landmarks = layout.Parent and layout.Parent:FindFirstChild("Landmarks")
			if landmarks and not table.find(solid, landmarks) then
				table.insert(solid, landmarks)
			end
		end
	end
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = solid
	return middles, params
end

-- The spot next to the nearest rock, wall or wreck, or nil if none is close.
local function atFoot(at: Vector3, solid: OverlapParams): Vector3?
	local nearest, spot = TO_FOOT, nil :: Vector3?
	for _, part in workspace:GetPartBoundsInRadius(at, TO_FOOT, solid) do
		local wall = part:GetClosestPointOnSurface(at)
		local away = flat(at - wall)
		local inside = part.CFrame:PointToObjectSpace(at):Abs() - part.Size / 2
		if part:IsA("Part") and math.max(inside.X, inside.Y, inside.Z) < 0 then
			away = -away -- out of a container, not deeper into it
		end
		if math.abs(wall.Y - at.Y) < LOW and away.Magnitude > 0.1 and away.Magnitude < nearest then
			nearest = away.Magnitude
			spot = flat(wall) + away.Unit * FROM_WALL + Vector3.yAxis * at.Y
		end
	end
	return spot
end

-- Puts a patch into its square. Returns nil while there is no ground yet, because it only comes with the player, and false
-- where nothing lies.
local function build(
	cell: Vector3,
	height: number,
	plants: { Model },
	stones: { Model },
	meadow: { Model },
	litter: { Model },
	params: RaycastParams,
	places: { Vector3 },
	solid: OverlapParams
): (Model | boolean)?
	local patch = Rules.patch(cell)
	if not patch then
		return false
	end
	local at = flat(cell) * Rules.CELL + patch.at + Vector3.yAxis * height
	local first = floorUnder(at, params)
	if not first then
		return nil
	end
	local hit: RaycastResult = first
	local ground: Rules.Ground = if hit.Normal.Y < LEVEL
		then "steep"
		elseif ROADS[hit.Material] then "road"
		elseif MEADOWS[hit.Material] and #meadow > 0 then "meadow"
		elseif MEADOWS[hit.Material] then "earth" -- dry grass, on a map without a meadow
		elseif EARTH[hit.Material] then "earth"
		else "loose"
	local grows, size = Rules.fits(patch, ground)
	if grows == false and #litter > 0 and not Rules.isStony(cell) then
		return false
	end
	if grows and not patch.isMeadow then
		local foot = atFoot(hit.Position, solid)
		if foot then
			at = Vector3.new(foot.X, at.Y, foot.Z)
			local moved = floorUnder(at, params)
			if not moved or moved.Normal.Y < LEVEL or ROADS[moved.Material] then
				return false
			end
			hit = moved
		else
			for _, middle in places do
				if flat(at - middle).Magnitude < PLACE_WIDE then
					return false
				end
			end
		end
	end
	local kinds = if patch.isMeadow then meadow elseif grows then plants else stones
	if grows == nil then
		local lies = Rules.litter(patch, ground)
		if not lies then
			return false
		end
		kinds, size = litter, lies
	end
	if #kinds == 0 then
		return false
	end
	local template = kinds[math.min(math.floor(patch.pick * #kinds) + 1, #kinds)]
	local deep = 0.3
	if patch.isMeadow and grows ~= nil then
		size *= MEADOW_GROWN
		deep = MEADOW_LOW
	end
	-- A patch is up to 450 studs wide, so its middle alone says nothing. It is turned any way, so its corners count all around.
	local extents = template:GetExtentsSize()
	if isOnLift(at, Vector3.new(extents.X, 0, extents.Z).Magnitude / 2 * size) then
		return false
	end
	-- It lies as the ground does, on the lower one of its two lines, or some of it hangs over a hollow.
	local reach = extents * size * 0.3
	local turned = CFrame.Angles(0, patch.turn, 0)
	local spots = {}
	for _, way in
		{
			turned.RightVector * reach.X,
			turned.RightVector * -reach.X,
			turned.LookVector * reach.Z,
			turned.LookVector * -reach.Z,
		}
	do
		local under = floorUnder(at + way, params)
		if not under or math.abs(under.Position.Y - hit.Position.Y) > way.Magnitude * 0.6 then
			return false
		end
		table.insert(spots, under.Position)
	end
	local up = (spots[1] - spots[2]):Cross(spots[3] - spots[4]).Unit
	local middle = (spots[1] + spots[2]) / 2
	local other = (spots[3] + spots[4]) / 2
	local low = Vector3.new(hit.Position.X, math.min(middle.Y, other.Y, hit.Position.Y), hit.Position.Z)
	if grows == nil then
		-- Its corners, too: the ground between two hollows can be level on both lines.
		local all = { hit.Position, unpack(spots) }
		for _, x in { -reach.X, reach.X } do
			for _, z in { -reach.Z, reach.Z } do
				local under = floorUnder(at + turned * Vector3.new(x, 0, z), params)
				if not under then
					return false
				end
				table.insert(all, under.Position)
			end
		end
		if not Rules.liesFlat(low, up, all) then
			return false
		end
	end
	local model = template:Clone()
	model:ScaleTo(size)
	model:PivotTo(CFrame.fromMatrix(low - up * deep * size, (spots[1] - spots[2]).Unit, up))
	return model
end

function GroundCover.start()
	-- A place without the new arena has none.
	local templates = ReplicatedStorage:WaitForChild("GroundCover", math.huge) :: Instance
	local plants: { Model }, stones: { Model }, meadow: { Model }, litter: { Model } = {}, {}, {}, {}
	for _, model in templates:GetChildren() do
		if model:IsA("Model") and Rules.isLoose(model.Name) then
			local isMeadow = string.match(model.Name, "^Meadow") ~= nil
			local isLitter = string.match(model.Name, "^Litter") ~= nil
			local grows = model:GetAttribute("Grows") and not isMeadow and not isLitter
			for _ = 1, if grows then OFTEN[string.match(model.Name, "^%a+")] or 1 else 1 do
				table.insert(
					if isMeadow then meadow elseif isLitter then litter elseif grows then plants else stones,
					model
				)
			end
		end
	end
	local function byName(a: Model, b: Model): boolean
		return a.Name < b.Name
	end
	table.sort(plants, byName)
	table.sort(stones, byName)
	table.sort(meadow, byName)
	table.sort(litter, byName)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { workspace.Terrain }
	params.IgnoreWater = true
	local folder = Instance.new("Folder")
	folder.Name = "GroundCover"
	folder.Parent = workspace

	-- What was put into each square. False is a square that stays empty.
	local known: { [Vector3]: Model | boolean } = {}
	-- The squares whose patch is out of reach and still has to go.
	local gone: { Vector3 } = {}
	-- The squares within reach, the nearest first, as steps from the camera's own.
	local steps: { Vector3 } = {}
	local reach, next = 0, 1
	local last: Vector3? = nil
	local places, solid = findPlaces()
	local changed: number? = os.clock()
	local function change()
		changed = os.clock()
	end
	CollectionService:GetInstanceAddedSignal(PLACE):Connect(change)
	CollectionService:GetInstanceRemovedSignal(PLACE):Connect(change)

	RunService.Heartbeat:Connect(function()
		local camera = workspace.CurrentCamera
		if not camera then
			return
		end
		local near = if UserInputService.PreferredInput == Enum.PreferredInput.Touch then PHONE_NEAR else NEAR
		if near ~= reach then
			reach, last = near, nil
			table.clear(steps)
			local far = math.ceil(near / Rules.CELL)
			for x = -far, far do
				for z = -far, far do
					local away = Vector3.new(x, 0, z).Magnitude * Rules.CELL
					if away <= near then
						table.insert(steps, Vector3.new(x, 0, z))
						for more = 1, if near == NEAR then Rules.CLUMP + MORE else 1 do
							table.insert(steps, Vector3.new(x, -more, z))
						end
					end
					if #meadow + #litter > 0 and near == NEAR and away <= MEADOW_NEAR then
						for more = 1, Rules.MEADOW do
							table.insert(steps, Vector3.new(x, more, z))
						end
					end
				end
			end
			table.sort(steps, function(a: Vector3, b: Vector3)
				return flat(a).Magnitude < flat(b).Magnitude
			end)
		end
		local position = camera.CFrame.Position
		local middle, wide = templates:GetAttribute("Middle"), templates:GetAttribute("Reach")
		if typeof(middle) ~= "Vector3" or typeof(wide) ~= "number" then
			return
		end
		if changed and os.clock() - changed > SETTLED then
			changed, last = nil, nil
			places, solid = findPlaces()
			for _, model in known do
				if typeof(model) == "Instance" then
					model:Destroy()
				end
			end
			table.clear(known)
			table.clear(gone)
		end
		local here = Rules.cell(position)
		if here ~= last then
			last, next = here, 1
			table.clear(gone)
			for cell, model in known do
				local reached = if cell.Y > 0 then MEADOW_NEAR else near
				if (flat(cell) - here).Magnitude * Rules.CELL > reached + STAYS then
					if typeof(model) == "Instance" then
						table.insert(gone, cell)
					else
						known[cell] = nil
					end
				end
			end
		end
		for _ = 1, math.min(Rules.AT_ONCE, #gone) do
			local cell = table.remove(gone) :: Vector3
			local model = known[cell]
			if typeof(model) == "Instance" then
				model:Destroy()
			end
			known[cell] = nil
		end
		local left, builds, stop = LOOKS, Rules.AT_ONCE, os.clock() + LOOK_TIME
		while left > 0 and builds > 0 and next <= #steps and os.clock() < stop do
			local cell = here + steps[next]
			next += 1
			if known[cell] == nil then
				left -= 1
				-- The hangar stands on ground of its own.
				local isInside = (flat(cell) * Rules.CELL - flat(middle)).Magnitude < wide
				local made = if isInside
					then build(cell, position.Y, plants, stones, meadow, litter, params, places, solid)
					else false
				if typeof(made) == "Instance" then
					builds -= 1
					made.Parent = folder
				end
				if made ~= nil then
					known[cell] = made
				end
			end
		end
		-- Ground that wasn't there yet gets another look once all others are done.
		if next > #steps and left == LOOKS then
			next = 1
		end
	end)
end

return GroundCover
