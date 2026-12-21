--!nocheck
-- Puts a few tall scrapyard cranes in the arena, so a pilot can find their way from anywhere. The modules change every
-- match, but the cranes stay, and each one stands out against the sky from across the arena. A wreck hangs from each
-- crane's jib high enough for mechs to drive under: the "crane and hanging wrecks" cover in DESIGN.md.
--
-- Run it in Studio after dressing.luau: `require(...)(seed)`. It replaces SoloYard.Arena.Landmarks. The cranes keep
-- away from the module sites and the lift pads, and clear the fill from under their feet. The shape and color are
-- Claude's choice, for Danny's agent to judge.

local AssetService = game:GetService("AssetService")

local COUNT = 4
-- How tall the mast stands, how far the jib reaches, and how far down the wreck hangs below it.
local MAST = 380
local JIB = 460
local CABLE = 150
-- Each crane keeps this far from a module site's middle and from a lift pad's middle, and its hanging wreck too.
local SITE_CLEAR = 420
local PAD_CLEAR = 300
local WALL_CLEAR = 650
-- Fill within this distance of a mast's foot is cleared away.
local FOOT_CLEAR = 90
local STEEP = 30
-- Rusted crane yellow, with darker steel for the ties and the cable.
local PAINT = { color = Color3.fromRGB(168, 122, 52), material = Enum.Material.CorrodedMetal }
local STEEL = { color = Color3.fromRGB(58, 62, 68), material = Enum.Material.DiamondPlate }

local function templates()
	local folder = game:GetService("ServerStorage").ModulePieces
	local cache = {}
	return function(name)
		if not cache[name] then
			local id = folder:GetAttribute(name)
			assert(id, `{name} has no uploaded mesh`)
			for attempt = 1, 5 do
				local ok, part = pcall(function()
					return AssetService:CreateMeshPartAsync(Content.fromAssetId(id), {
						CollisionFidelity = Enum.CollisionFidelity.Hull,
						RenderFidelity = Enum.RenderFidelity.Automatic,
					})
				end)
				if ok then
					cache[name] = part
					break
				end
				task.wait(attempt * 2)
			end
			assert(cache[name], `{name} could not be loaded`)
		end
		return cache[name]
	end
end

return function(seed)
	local yard = workspace.SoloYard
	local arena = yard.Arena
	local middle = yard:GetPivot()
	local apothem = yard:GetAttribute("ArenaApothem")
	local random = Random.new(seed or 1)
	local piece = templates()

	local old = arena:FindFirstChild("Landmarks")
	if old then
		old:Destroy()
	end
	local root = Instance.new("Folder")
	root.Name = "Landmarks"

	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	rays.FilterDescendantsInstances = { workspace.Terrain }
	local function ground(x, z)
		local hit = workspace:Raycast(middle * Vector3.new(x, 2000, z), Vector3.new(0, -4000, 0), rays)
		return hit and middle:PointToObjectSpace(hit.Position).Y
	end

	local avoid = {}
	for _, slot in arena.ModuleSlots:GetChildren() do
		local at = middle:PointToObjectSpace(slot.Position)
		table.insert(avoid, { at = Vector2.new(at.X, at.Z), clear = SITE_CLEAR })
	end
	local dressing = arena:FindFirstChild("Dressing")
	if dressing then
		for _, pad in dressing:GetChildren() do
			if pad.Name == "LiftPad" then
				local at = middle:PointToObjectSpace(pad.Position)
				table.insert(avoid, { at = Vector2.new(at.X, at.Z), clear = PAD_CLEAR })
			end
		end
	end
	local function free(point)
		if point.Magnitude > apothem - WALL_CLEAR then
			return false
		end
		for _, spot in avoid do
			if (spot.at - point).Magnitude < spot.clear then
				return false
			end
		end
		return true
	end

	-- Level, free spots whose hanging wreck can swing to a free spot too.
	local options = {}
	for x = -apothem, apothem, 60 do
		for z = -apothem, apothem, 60 do
			local point = Vector2.new(x + random:NextNumber(-20, 20), z + random:NextNumber(-20, 20))
			if free(point) then
				local low, high = math.huge, -math.huge
				for _, offset in
					{ Vector2.new(-30, -30), Vector2.new(30, -30), Vector2.new(-30, 30), Vector2.new(30, 30) }
				do
					local y = ground(point.X + offset.X, point.Y + offset.Y) or -math.huge
					low, high = math.min(low, y), math.max(high, y)
				end
				if high - low <= STEEP then
					local yaws = {}
					for turn = 0, 7 do
						local yaw = turn * math.pi / 4 + random:NextNumber(-0.3, 0.3)
						local hook = point + Vector2.new(math.cos(yaw), math.sin(yaw)) * JIB * 0.7
						if free(hook) then
							table.insert(yaws, yaw)
						end
					end
					if #yaws > 0 then
						table.insert(options, { at = point, floor = low, yaw = yaws[random:NextInteger(1, #yaws)] })
					end
				end
			end
		end
	end
	assert(#options >= COUNT, "Too little free ground for the cranes")

	-- The first crane goes anywhere, then each next one as far as possible from those already standing.
	local chosen = { options[random:NextInteger(1, #options)] }
	while #chosen < COUNT do
		local best, distance = nil, -1
		for _, option in options do
			local nearest = math.huge
			for _, crane in chosen do
				nearest = math.min(nearest, (option.at - crane.at).Magnitude)
			end
			if nearest > distance then
				best, distance = option, nearest
			end
		end
		table.insert(chosen, best)
	end

	local count = 0
	local function put(model, name, size, frame, paint)
		local part = piece(name):Clone()
		part.Name = name
		part.Size = size
		part.CFrame = frame
		part.Anchored = true
		part.Color = paint.color
		part.Material = paint.material
		part:SetAttribute("YardPiece", name)
		part.Parent = model
		count += 1
		return part
	end
	-- A rod or girder from one point to another: their long side is X.
	local function span(model, name, from, to, thick, deep, paint)
		local length = (to - from).Magnitude
		local up = if math.abs((to - from).Unit.Y) > 0.99 then Vector3.xAxis else Vector3.yAxis
		local frame = CFrame.lookAt((from + to) / 2, to, up) * CFrame.Angles(0, math.pi / 2, 0)
		return put(model, name, Vector3.new(length, thick, deep), frame, paint)
	end

	for index, crane in chosen do
		local model = Instance.new("Model")
		model.Name = `Crane{index}`
		local base = middle * CFrame.new(crane.at.X, crane.floor, crane.at.Y) * CFrame.Angles(0, -crane.yaw, 0)
		model:SetAttribute("Landmark", "Crane")

		-- The foot, half sunk so it never floats on the slope.
		put(model, "Slab", Vector3.new(120, 26, 120), base * CFrame.new(0, 4, 0), STEEL)
		-- The mast: four legs in sections, with a cross brace on each face of every section.
		local legs =
			{ Vector3.new(-28, 0, -28), Vector3.new(28, 0, -28), Vector3.new(28, 0, 28), Vector3.new(-28, 0, 28) }
		local SECTION = MAST / 4
		for level = 0, 3 do
			local bottom, top = level * SECTION, (level + 1) * SECTION
			for leg, corner in legs do
				span(
					model,
					"Girder",
					(base * (corner + Vector3.new(0, bottom, 0))),
					base * (corner + Vector3.new(0, top + 2, 0)),
					16,
					12,
					PAINT
				)
				local nextCorner = legs[leg % 4 + 1]
				local from = if level % 2 == 0
					then corner + Vector3.new(0, bottom + 6, 0)
					else corner + Vector3.new(0, top - 6, 0)
				local to = if level % 2 == 0
					then nextCorner + Vector3.new(0, top - 6, 0)
					else nextCorner + Vector3.new(0, bottom + 6, 0)
				span(model, "Beam", base * from, base * to, 5, 5, PAINT)
			end
		end
		-- The cabin under the jib, and the tip of the mast above it.
		put(model, "Chunk", Vector3.new(44, 34, 40), base * CFrame.new(0, MAST + 18, 34), STEEL)
		local peak = base * Vector3.new(0, MAST + 110, 0)
		for _, corner in legs do
			span(model, "Beam", base * (corner * 0.7 + Vector3.new(0, MAST + 8, 0)), peak, 6, 6, PAINT)
		end
		-- The jib reaches out along X, the counter jib back, both in sections so the girders keep their detail.
		for side = -1, 1, 2 do
			for step = 0, 3 do
				local from = Vector3.new(step * JIB / 4, MAST + 6, side * 16)
				local to = Vector3.new((step + 1) * JIB / 4 + 2, MAST + 6, side * 16)
				span(model, "Girder", base * from, base * to, 24, 12, PAINT)
			end
			span(
				model,
				"Girder",
				base * Vector3.new(0, MAST + 6, side * 16),
				base * Vector3.new(-160, MAST + 6, side * 16),
				24,
				12,
				PAINT
			)
		end
		put(model, "Chunk", Vector3.new(50, 56, 50), base * CFrame.new(-140, MAST - 22, 0), STEEL)
		span(model, "Rod", peak, base * Vector3.new(JIB, MAST + 12, 0), 3, 3, STEEL)
		span(model, "Rod", peak, base * Vector3.new(-150, MAST + 12, 0), 3, 3, STEEL)
		-- The trolley, the cable and the wreck hanging from it, turned a little as if it still swings.
		local reach = JIB * 0.7
		put(model, "Chunk", Vector3.new(30, 14, 36), base * CFrame.new(reach, MAST - 6, 0), STEEL)
		span(
			model,
			"Rod",
			base * Vector3.new(reach, MAST - 12, 0),
			base * Vector3.new(reach, MAST - CABLE, 0),
			4,
			4,
			STEEL
		)
		local hook = base
			* CFrame.new(reach, MAST - CABLE - 30, 0)
			* CFrame.Angles(
				random:NextNumber(-0.25, 0.25),
				random:NextNumber(0, math.pi),
				random:NextNumber(-0.25, 0.25)
			)
		put(model, "Armor", Vector3.new(130, 22, 90), hook * CFrame.Angles(0, 0, math.pi / 2), STEEL)
		put(model, "Drum", Vector3.new(72, 60, 60), hook * CFrame.new(0, -8, 38), PAINT)
		put(model, "SheetA", Vector3.new(90, 8, 60), hook * CFrame.new(0, 16, -34) * CFrame.Angles(0.5, 0, 0.3), STEEL)

		model.PrimaryPart = model:FindFirstChild("Slab")
		model.Parent = root

		-- Clear the fill from under the mast.
		if dressing then
			for _, item in dressing:GetChildren() do
				if item.Name ~= "LiftPad" then
					local at = middle:PointToObjectSpace(item:GetPivot().Position)
					if (Vector2.new(at.X, at.Z) - crane.at).Magnitude < FOOT_CLEAR then
						item:Destroy()
					end
				end
			end
		end
	end

	root.Parent = arena
	return `{#chosen} cranes, {count} pieces`
end
