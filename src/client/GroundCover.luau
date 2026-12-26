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

-- Patches stand while the camera is this close, in studs, and go away this much farther out. From farther away a tuft is less
-- than two pixels high, so nobody sees it come. Phones show fewer.
local NEAR, PHONE_NEAR, STAYS = 1500, 650, 170
-- The carpet of a meadow and the litter on open ground end here, and phones have none.
local MEADOW_NEAR = 1000
-- How many squares one frame may look at. Each costs up to five rays.
local LOOKS = 10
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

-- Puts a patch into its square. Returns nil while there is no ground yet, because it only comes with the player, and false
-- where nothing lies.
local function build(
	cell: Vector3,
	height: number,
	plants: { Model },
	stones: { Model },
	meadow: { Model },
	litter: { Model },
	params: RaycastParams
): (Model | boolean)?
	local patch = Rules.patch(cell)
	if not patch then
		return false
	end
	local at = flat(cell) * Rules.CELL + patch.at + Vector3.yAxis * height
	local hit = floorUnder(at, params)
	if not hit then
		return nil
	end
	local ground: Rules.Ground = if hit.Normal.Y < LEVEL
		then "steep"
		elseif ROADS[hit.Material] then "road"
		elseif MEADOWS[hit.Material] then "meadow"
		elseif EARTH[hit.Material] then "earth"
		else "loose"
	local grows, size = Rules.fits(patch, ground)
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
	local model = template:Clone()
	model:ScaleTo(size)
	model:PivotTo(CFrame.fromMatrix(low - up * 0.3 * size, (spots[1] - spots[2]).Unit, up))
	return model
end

function GroundCover.start()
	-- A place without the new arena has none.
	local templates = ReplicatedStorage:WaitForChild("GroundCover", math.huge) :: Instance
	local plants: { Model }, stones: { Model }, meadow: { Model }, litter: { Model } = {}, {}, {}, {}
	for _, model in templates:GetChildren() do
		if model:IsA("Model") then
			local carpet = if string.match(model.Name, "^Meadow")
				then meadow
				elseif string.match(model.Name, "^Litter") then litter
				else nil
			table.insert(carpet or if model:GetAttribute("Grows") then plants else stones, model)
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
	-- The squares within reach, the nearest first, as steps from the camera's own.
	local steps: { Vector3 } = {}
	local reach, next = 0, 1
	local last: Vector3? = nil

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
						for more = 1, if near == NEAR then Rules.CLUMP else 1 do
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
		local here = Rules.cell(position)
		if here ~= last then
			last, next = here, 1
			for cell, model in known do
				local reached = if cell.Y > 0 then MEADOW_NEAR else near
				if (flat(cell) - here).Magnitude * Rules.CELL > reached + STAYS then
					if typeof(model) == "Instance" then
						model:Destroy()
					end
					known[cell] = nil
				end
			end
		end
		local left = LOOKS
		while left > 0 and next <= #steps do
			local cell = here + steps[next]
			next += 1
			if known[cell] == nil then
				left -= 1
				-- The hangar stands on ground of its own.
				local isInside = (flat(cell) * Rules.CELL - flat(middle)).Magnitude < wide
				local made = if isInside then build(cell, position.Y, plants, stones, meadow, litter, params) else false
				if typeof(made) == "Instance" then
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
