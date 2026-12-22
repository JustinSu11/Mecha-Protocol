--!nocheck
-- Puts a few tall scrapyard cranes in the arena, so a pilot can find their way from anywhere. The modules change every
-- match, but the cranes stay, and each one stands out against the sky from across the arena. A wreck hangs from each
-- crane's jib high enough for mechs to drive under: the "crane and hanging wrecks" cover in DESIGN.md.
--
-- Run it in Studio last, after dressing.luau and cover.luau, with crane.luau next to it: `require(...)(seed)`. It replaces
-- SoloYard.Arena.Landmarks. A crane that already stands stays where it is and only turns, or moves to the nearest place
-- where its wreck hangs free. The cranes keep away from the module sites and the lift pads, and clear the fill from under
-- their feet and their wrecks. It stops with an error if a mech can't pass under one of them.
--
-- `require(...)(nil, "check")` changes nothing and measures the room under every crane. Run it after every change to the
-- terrain, the dressing or the cover. The shape and color are Claude's choice, for Danny's agent to judge.

local AssetService = game:GetService("AssetService")

local Crane = require(script.Parent.crane)

local COUNT = 4
local MAST, JIB, CABLE = Crane.MAST, Crane.JIB, Crane.CABLE
-- Each crane keeps this far from a module site's middle and from a lift pad's middle, and its hanging wreck too.
local SITE_CLEAR = 420
local PAD_CLEAR = 300
local WALL_CLEAR = 650
-- Fill within this distance of a mast's foot is cleared away.
local FOOT_CLEAR = 90
-- And within this distance of the wreck's middle, so scrap on the ground doesn't close the way under it.
local WRECK_CLEAR = 90
-- How far the wreck reaches from its cable, so it never hangs over a module, which changes every match.
local LOAD_REACH = 90
-- How finely a place is tried, and how finely the finished crane is measured.
local TRY_STEP, CHECK_STEP = 20, 5
-- The room a place needs on top of the headroom when it is tried, because the finer check can find higher ground.
local TRY_MARGIN = 15
local STEEP = 30
-- Rusted crane yellow in the arena's own rust texture (arena_materials.luau), with darker steel for the ties and the cable.
local PAINT = { color = Color3.fromRGB(168, 122, 52), material = Enum.Material.CorrodedMetal, variant = "YardRust" }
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

-- Everything of a crane that hangs over the ground: all but the mast, its foot and what sits on top of it.
local function overhang(model)
	local foot = model:FindFirstChild("Slab").Position
	local boxes = {}
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") and ((part.Position - foot) * Vector3.new(1, 0, 1)).Magnitude > 50 then
			table.insert(boxes, { size = part.Size, frame = part.CFrame })
		end
	end
	return boxes
end

return function(seed, stage)
	local yard = workspace.SoloYard
	local arena = yard.Arena
	local middle = yard:GetPivot()
	local apothem = yard:GetAttribute("ArenaApothem")
	local random = Random.new(seed or 1)

	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	rays.FilterDescendantsInstances = { workspace.Terrain }
	-- The highest solid thing at a place in the world, cranes aside: terrain, fill, props or a module.
	local solids = { workspace.Terrain }
	for _, child in arena:GetChildren() do
		if child.Name ~= "Landmarks" then
			table.insert(solids, child)
		end
	end
	local solidRays = RaycastParams.new()
	solidRays.FilterType = Enum.RaycastFilterType.Include
	solidRays.FilterDescendantsInstances = solids
	solidRays.RespectCanCollide = true
	local function solid(x, z)
		local hit = workspace:Raycast(Vector3.new(x, middle.Y + 2000, z), Vector3.new(0, -4000, 0), solidRays)
		if hit then
			return hit.Position.Y, hit.Instance
		end
		return nil
	end

	-- The terrain alone, as the widest mech stands on it. Fill can't carry a mech at its full height, and `solid` covers it.
	local function bare(x, z)
		local hit = workspace:Raycast(Vector3.new(x, middle.Y + 2000, z), Vector3.new(0, -4000, 0), rays)
		return hit and hit.Position.Y
	end
	local wide = Crane.under(bare)

	local old = arena:FindFirstChild("Landmarks")
	if stage == "check" then
		local report, blocked = {}, 0
		for _, model in old:GetChildren() do
			local room, what = Crane.clearance(overhang(model), solid, CHECK_STEP)
			local wideRoom = Crane.clearance(overhang(model), wide, CHECK_STEP)
			if room < Crane.HEADROOM or wideRoom < Crane.WIDE_ROOM then
				blocked += 1
			end
			table.insert(
				report,
				string.format(
					"%s %.0f over %s, %.0f for the widest mech",
					model.Name,
					room,
					what and what:GetFullName() or "?",
					wideRoom
				)
			)
		end
		table.sort(report)
		return `{blocked} of {#report} cranes have less than {Crane.HEADROOM} studs of room, or {Crane.WIDE_ROOM} for the widest mech: {table.concat(
			report,
			", "
		)}`
	end

	local piece = templates()
	local root = Instance.new("Folder")
	root.Name = "Landmarks"

	local function ground(x, z)
		local hit = workspace:Raycast(middle * Vector3.new(x, 2000, z), Vector3.new(0, -4000, 0), rays)
		return hit and middle:PointToObjectSpace(hit.Position).Y
	end

	local avoid, slots = {}, {}
	for _, slot in arena.ModuleSlots:GetChildren() do
		local at = middle:PointToObjectSpace(slot.Position)
		table.insert(avoid, { at = Vector2.new(at.X, at.Z), clear = SITE_CLEAR })
		table.insert(slots, at)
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

	local slotReach = yard:GetAttribute("SlotSize") / 2 + LOAD_REACH
	local function clearOfModules(point)
		for _, at in slots do
			if math.abs(at.X - point.X) < slotReach and math.abs(at.Z - point.Y) < slotReach then
				return false
			end
		end
		return true
	end

	-- The height of the ground under a mast here, or nil if it is too steep.
	local function footing(point)
		local low, high = math.huge, -math.huge
		for _, offset in { Vector2.new(-30, -30), Vector2.new(30, -30), Vector2.new(-30, 30), Vector2.new(30, 30) } do
			local y = ground(point.X + offset.X, point.Y + offset.Y) or -math.huge
			low, high = math.min(low, y), math.max(high, y)
		end
		return if high - low <= STEEP then low else nil
	end

	-- Level, free spots.
	local options = {}
	for x = -apothem, apothem, 60 do
		for z = -apothem, apothem, 60 do
			local point = Vector2.new(x + random:NextNumber(-20, 20), z + random:NextNumber(-20, 20))
			if free(point) and footing(point) then
				table.insert(options, point)
			end
		end
	end
	assert(#options >= COUNT, "Too little free ground for the cranes")

	-- The cranes that stand stay the landmarks pilots know. Otherwise the first one goes anywhere, then each next one as
	-- far as possible from the others.
	local wanted = {}
	for _, model in if old then old:GetChildren() else {} do
		local at = middle:PointToObjectSpace(model:FindFirstChild("Slab").Position)
		table.insert(wanted, Vector2.new(at.X, at.Z))
	end
	if #wanted == 0 then
		table.insert(wanted, options[random:NextInteger(1, #options)])
	end
	while #wanted < COUNT do
		local best, distance = nil, -1
		for _, option in options do
			local nearest = math.huge
			for _, crane in wanted do
				nearest = math.min(nearest, (option - crane).Magnitude)
			end
			if nearest > distance then
				best, distance = option, nearest
			end
		end
		table.insert(wanted, best)
	end

	local function frameAt(crane)
		return middle * CFrame.new(crane.at.X, crane.floor, crane.at.Y) * CFrame.Angles(0, -crane.yaw, 0)
	end
	-- The turn that leaves the most room over the terrain, or nil if no turn leaves enough.
	local function bestTurn(point, floor, swing)
		local best, most = nil, Crane.HEADROOM + TRY_MARGIN
		for turn = 0, 23 do
			local yaw = turn * math.pi / 12
			local hook = point + Vector2.new(math.cos(yaw), math.sin(yaw)) * Crane.REACH
			if free(hook) and clearOfModules(hook) then
				local crane = { at = point, floor = floor, yaw = yaw, swing = swing }
				local base = frameAt(crane)
				local boxes = {
					{ size = Vector3.new(JIB + 160, 24, 44), frame = base * CFrame.new((JIB - 160) / 2, MAST + 6, 0) },
					{ size = Crane.COUNTERWEIGHT.size, frame = base * Crane.COUNTERWEIGHT.frame },
				}
				for _, item in Crane.load(swing) do
					table.insert(boxes, { size = item.size, frame = base * item.frame })
				end
				local room = Crane.clearance(boxes, bare, TRY_STEP)
				if room > most and Crane.clearance(boxes, wide, TRY_STEP) >= Crane.WIDE_ROOM + TRY_MARGIN then
					best, most = crane, room
				end
			end
		end
		return best
	end
	local chosen = {}
	for _, spot in wanted do
		local swing =
			CFrame.Angles(random:NextNumber(-0.25, 0.25), random:NextNumber(0, math.pi), random:NextNumber(-0.25, 0.25))
		local tries = table.clone(options)
		table.sort(tries, function(a, b)
			return (a - spot).Magnitude < (b - spot).Magnitude
		end)
		table.insert(tries, 1, spot)
		local crane
		for _, point in tries do
			local floor = footing(point)
			crane = floor and bestTurn(point, floor, swing)
			if crane then
				crane.moved = (point - spot).Magnitude
				break
			end
			task.wait()
		end
		assert(crane, "No place where a crane's wreck hangs free")
		table.insert(chosen, crane)
	end

	local fills = {}
	for _, folder in { dressing or false, arena:FindFirstChild("Cover") or false } do
		if folder then
			table.insert(fills, folder)
			local props = folder:FindFirstChild("Props")
			if props then
				table.insert(fills, props)
			end
		end
	end

	local count, cleared, report = 0, 0, {}
	local function put(model, name, size, frame, paint)
		local part = piece(name):Clone()
		part.Name = name
		part.Size = size
		part.CFrame = frame
		part.Anchored = true
		part.Color = paint.color
		part.Material = paint.material
		part.MaterialVariant = paint.variant or ""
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
		local base = frameAt(crane)
		model:SetAttribute("Landmark", "Crane")

		-- The foot, half sunk so it never floats on the slope.
		put(model, "Slab", Vector3.new(120, 26, 120), base * CFrame.new(0, 4, 0), STEEL)
		-- The mast: four straight legs in sections, with a cross brace on each face of every section.
		local legs =
			{ Vector3.new(-28, 0, -28), Vector3.new(28, 0, -28), Vector3.new(28, 0, 28), Vector3.new(-28, 0, 28) }
		local SECTION = MAST / 4
		for level = 0, 3 do
			local bottom, top = level * SECTION, (level + 1) * SECTION
			for leg, corner in legs do
				span(
					model,
					"Beam",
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
		-- The jib reaches out along X, the counter jib back, both in sections. Their rails
		-- are straight beams, because bent girders looked broken where they meet (Danny's agent, D112).
		for side = -1, 1, 2 do
			for step = 0, 3 do
				local from = Vector3.new(step * JIB / 4, MAST + 6, side * 16)
				local to = Vector3.new((step + 1) * JIB / 4 + 2, MAST + 6, side * 16)
				span(model, "Beam", base * from, base * to, 24, 12, PAINT)
			end
			span(
				model,
				"Beam",
				base * Vector3.new(0, MAST + 6, side * 16),
				base * Vector3.new(-160, MAST + 6, side * 16),
				24,
				12,
				PAINT
			)
		end
		put(model, "Chunk", Crane.COUNTERWEIGHT.size, base * Crane.COUNTERWEIGHT.frame, STEEL)
		span(model, "Rod", peak, base * Vector3.new(JIB, MAST + 12, 0), 3, 3, STEEL)
		span(model, "Rod", peak, base * Vector3.new(-150, MAST + 12, 0), 3, 3, STEEL)
		-- The trolley, the cable and the wreck hanging from it, turned a little as if it still swings.
		local reach = Crane.REACH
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
		for _, item in Crane.load(crane.swing) do
			put(model, item.name, item.size, base * item.frame, if item.name == "Drum" then PAINT else STEEL)
		end

		model.PrimaryPart = model:FindFirstChild("Slab")
		model.Parent = root

		-- Clear the fill from under the mast and the wreck. The cover's terrain stays.
		local hook = crane.at + Vector2.new(math.cos(crane.yaw), math.sin(crane.yaw)) * Crane.REACH
		for _, folder in fills do
			for _, item in folder:GetChildren() do
				if (item:IsA("Model") or item:IsA("BasePart")) and item.Name ~= "LiftPad" then
					local at = middle:PointToObjectSpace(item:GetPivot().Position)
					local spot = Vector2.new(at.X, at.Z)
					if (spot - crane.at).Magnitude < FOOT_CLEAR or (spot - hook).Magnitude < WRECK_CLEAR then
						item:Destroy()
						cleared += 1
					end
				end
			end
		end
		-- And whatever stands too tall under the wreck.
		local boxes = overhang(model)
		local room, what = Crane.clearance(boxes, solid, CHECK_STEP)
		while room < Crane.HEADROOM do
			local item = what
			while item and not table.find(fills, item.Parent) do
				item = item.Parent
			end
			assert(item, `{model.Name} has only {math.floor(room)} studs of room over {what:GetFullName()}`)
			item:Destroy()
			cleared += 1
			room, what = Crane.clearance(boxes, solid, CHECK_STEP)
		end
		local wideRoom = Crane.clearance(boxes, wide, CHECK_STEP)
		assert(wideRoom >= Crane.WIDE_ROOM, `{model.Name} has only {math.floor(wideRoom)} studs for the widest mech`)
		table.insert(
			report,
			string.format(
				"%s %.0f studs of room, %.0f for the widest mech, moved %.0f",
				model.Name,
				room,
				wideRoom,
				crane.moved
			)
		)
	end

	if old then
		old:Destroy()
	end
	root.Parent = arena
	return `{#chosen} cranes, {count} pieces, {cleared} pieces of fill cleared: {table.concat(report, ", ")}`
end
