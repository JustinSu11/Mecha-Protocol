--!nocheck
-- Breaks up the arena's open ground with cover tall enough to hide a mech, where a cockpit sees farthest.
--
-- Justin said on 2026-12-21 that the arena is too open. Measured from cockpit height, 50 studs over the ground, 61% of
-- the arena saw 800 studs or more in at least half of 16 directions. Good maps fix open ground with clumps of solid
-- cover and a mix of short and long sightlines (Level Design Book, "Map balance" and "Cover"), so this script:
--
-- 1. measures that openness on a grid,
-- 2. fills the ground with props, the way trees fill the ground of other games (Justin asked for that on 2026-12-21, in
--    the yard's theme): towers of crushed cars, bent girder pylons, upright pipes. They stand in groves in some places
--    and alone in others, and grow thicker where the ground is most open,
-- 3. puts a bulldozed berm of dirt and scrap at the most open spot: a curved ridge of terrain, high enough to hide a
--    mech, with big plates and girders pushed into its flank,
-- 4. measures again around it, and repeats until the open share is under TARGET or MAX_SITES is reached.
--
-- It keeps off the module sites, the lift pads and the wall, and it leaves LANES open on purpose: long sightlines between
-- landmarks, for long-range weapons. Run it in Studio after dressing.luau: `require(...)(seed)`, then `require(...)(seed, "fill")` for a second pass
-- of props in what is still open. It replaces
-- SoloYard.Arena.Cover and adds terrain, so save a place version first and run the check of landmarks.luau afterwards. The numbers are Claude's choice, to tune in play.

local AssetService = game:GetService("AssetService")

-- Cockpit height over the ground, how far counts as a long sightline, and the grid the openness is measured on.
local EYE = 50
local FAR = 800
local GRID = 100
local DIRECTIONS = 16
-- A spot is open when at least this many of the directions see FAR.
local OPEN_DIRECTIONS = 8
local TARGET = 0.25
local MAX_SITES = 48
-- Keep-outs, in studs from the middle of a module site, a lift pad and the arena's wall.
local SITE_CLEAR = 400
local PAD_CLEAR = 270
local WALL_CLEAR = 420
-- Off the strip between a crane's mast and its hanging wreck, so mechs can pass under it (landmarks.luau).
local CRANE_CLEAR = 150
-- No two berms closer than this, so they stay clumps with ground to fight over between them.
local BERM_GAP = 330
-- Berm size: a curved ridge this long and this high over the ground.
local LENGTH = { 220, 340 }
local HEIGHT = { 70, 105 }
-- Props: candidate spots this far apart, how wide a grove is, and the chance of a prop in the thickest and thinnest
-- ground. Open ground raises the chance by up to OPEN_BOOST.
local PROP_STEP = 70
local GROVE = 700
local THICK, THIN, OPEN_BOOST = 0.55, 0.03, 0.25
local PROP_CLEAR = 150
-- The fill pass goes this close to a lift pad's middle and to the wall.
local FILL_PAD, FILL_WALL = 165, 260
-- Corridors left open: lines between these pairs of module sites stay free of berms within this distance.
local LANE_WIDTH = 110
local LANES = { { "Slot05", "Slot07" }, { "Slot15", "Slot06" }, { "Slot02", "Slot11" } }

local function templates()
	local folder = game:GetService("ServerStorage").ModulePieces
	local cache = {}
	return function(name)
		if not cache[name] then
			local id = folder:GetAttribute(name)
			assert(id, `{name} has no uploaded mesh`)
			cache[name] = AssetService:CreateMeshPartAsync(Content.fromAssetId(id), {
				CollisionFidelity = Enum.CollisionFidelity.Hull,
				RenderFidelity = Enum.RenderFidelity.Automatic,
			})
		end
		return cache[name]
	end
end

local function segmentDistance(p, a, b)
	local ab = b - a
	local t = math.clamp((p - a):Dot(ab) / ab:Dot(ab), 0, 1)
	return (p - (a + ab * t)).Magnitude
end

return function(seed, stage)
	local yard = workspace.SoloYard
	local arena = yard.Arena
	local middle = yard:GetPivot()
	local apothem = yard:GetAttribute("ArenaApothem")
	local random = Random.new(seed or 1)
	local piece = templates()
	local terrain = workspace.Terrain
	-- The same paints as the dressing: the most used colors of the module pieces.
	local colors = {}
	for _, d in arena.Dressing:GetDescendants() do
		if d:IsA("MeshPart") and d:GetAttribute("YardPiece") and #colors < 40 then
			table.insert(colors, { material = d.Material, color = d.Color })
		end
	end

	local old = arena:FindFirstChild("Cover")
	if old and stage ~= "fill" then
		old:Destroy()
		old = nil
	end
	local root = old or Instance.new("Folder")
	root.Name = "Cover"
	root.Parent = arena

	local down = RaycastParams.new()
	down.FilterType = Enum.RaycastFilterType.Include
	down.FilterDescendantsInstances = { terrain }
	local sight = RaycastParams.new()
	sight.FilterType = Enum.RaycastFilterType.Include
	sight.FilterDescendantsInstances = { terrain, arena }

	local function ground(x, z)
		local hit = workspace:Raycast(middle * Vector3.new(x, 2000, z), Vector3.new(0, -4000, 0), down)
		return hit and hit.Position.Y
	end

	local sites, slots = {}, {}
	for _, slot in arena.ModuleSlots:GetChildren() do
		local p = middle:PointToObjectSpace(slot.Position)
		table.insert(sites, Vector2.new(p.X, p.Z))
		slots[slot.Name] = Vector2.new(p.X, p.Z)
	end
	local pads = {}
	for _, pad in arena.Dressing:GetChildren() do
		if pad.Name == "LiftPad" then
			local p = middle:PointToObjectSpace(pad.Position)
			table.insert(pads, Vector2.new(p.X, p.Z))
		end
	end
	local lanes = {}
	for _, pair in LANES do
		if slots[pair[1]] and slots[pair[2]] then
			table.insert(lanes, { slots[pair[1]], slots[pair[2]] })
		end
	end
	-- From each crane's foot to the lowest piece it carries, which is part of the hanging wreck.
	local cranes = {}
	local landmarks = arena:FindFirstChild("Landmarks")
	for _, model in if landmarks then landmarks:GetChildren() else {} do
		local foot, lowest = model:FindFirstChild("Slab").Position, nil
		for _, part in model:GetChildren() do
			local away = ((part.Position - foot) * Vector3.new(1, 0, 1)).Magnitude
			if away > 200 and (not lowest or part.Position.Y < lowest.Y) then
				lowest = part.Position
			end
		end
		local a, b = middle:PointToObjectSpace(foot), middle:PointToObjectSpace(lowest)
		table.insert(cranes, { Vector2.new(a.X, a.Z), Vector2.new(b.X, b.Z) })
	end
	local function underCrane(p)
		for _, crane in cranes do
			if segmentDistance(p, crane[1], crane[2]) < CRANE_CLEAR then
				return true
			end
		end
		return false
	end
	local berms = {}

	local function allowed(p)
		if p.Magnitude > apothem - WALL_CLEAR or underCrane(p) then
			return false
		end
		for _, s in sites do
			if (s - p).Magnitude < SITE_CLEAR then
				return false
			end
		end
		for _, s in pads do
			if (s - p).Magnitude < PAD_CLEAR then
				return false
			end
		end
		for _, s in berms do
			if (s - p).Magnitude < BERM_GAP then
				return false
			end
		end
		for _, lane in lanes do
			if segmentDistance(p, lane[1], lane[2]) < LANE_WIDTH then
				return false
			end
		end
		return true
	end

	-- Openness of one grid cell: how many of the directions see FAR from cockpit height.
	local function openness(x, z)
		local y = ground(x, z)
		if not y then
			return nil
		end
		local eye = middle * Vector3.new(x, 0, z)
		eye = Vector3.new(eye.X, y + EYE, eye.Z)
		local open = 0
		for i = 0, DIRECTIONS - 1 do
			local a = i / DIRECTIONS * 2 * math.pi
			if not workspace:Raycast(eye, Vector3.new(math.cos(a), 0, math.sin(a)) * FAR, sight) then
				open += 1
			end
		end
		return open
	end

	local cells, byKey = {}, {}
	local reach = math.floor(apothem * 0.92 / GRID) * GRID
	local function key(x, z)
		return math.round(x / GRID) .. "," .. math.round(z / GRID)
	end
	for x = -reach, reach, GRID do
		for z = -reach, reach, GRID do
			if x * x + z * z < reach * reach then
				local c = { p = Vector2.new(x, z), open = openness(x, z) }
				table.insert(cells, c)
				byKey[key(x, z)] = c
			end
		end
		task.wait()
	end
	-- The cells within `radius` of `p`.
	local function around(p, radius)
		local out = {}
		local n = math.ceil(radius / GRID)
		for i = -n, n do
			for j = -n, n do
				local c = byKey[key(p.X + i * GRID, p.Y + j * GRID)]
				if c and (c.p - p).Magnitude < radius then
					table.insert(out, c)
				end
			end
		end
		return out
	end
	local function share()
		local open, total = 0, 0
		for _, c in cells do
			if c.open then
				total += 1
				if c.open >= OPEN_DIRECTIONS then
					open += 1
				end
			end
		end
		return open / total
	end
	local before = share()

	local cluster
	local function put(name, size, frame)
		local part = piece(name):Clone()
		part.Name = name
		part.Size = size
		part.CFrame = frame
		part.Anchored = true
		part:SetAttribute("YardPiece", name)
		local pick = colors[random:NextInteger(1, #colors)]
		part.Material, part.Color = pick.material, pick.color
		part.Parent = cluster
		return part
	end

	-- A ridge of overlapping balls of dirt along an arc, sunk so only their tops show, with a rocky crest.
	local function berm(at, yaw)
		local length = random:NextNumber(LENGTH[1], LENGTH[2])
		local high = random:NextNumber(HEIGHT[1], HEIGHT[2])
		local bend = random:NextNumber(-0.5, 0.5)
		local steps = math.ceil(length / 30)
		local radius = high * 1.25
		local forward, side = Vector2.new(math.cos(yaw), math.sin(yaw)), Vector2.new(-math.sin(yaw), math.cos(yaw))
		local crest = {}
		for i = 0, steps do
			local t = i / steps - 0.5
			local taper = 1 - (2 * t) ^ 4
			local p = at + forward * (t * length) + side * (bend * length * (t * t - 0.25))
			local y = ground(p.X, p.Y)
			if y then
				local top = y + high * (0.35 + 0.65 * taper)
				local world = middle * Vector3.new(p.X, 0, p.Y)
				terrain:FillBall(Vector3.new(world.X, top - radius, world.Z), radius, Enum.Material.Ground)
				terrain:FillBall(
					Vector3.new(world.X, top - radius * 0.5 - 6, world.Z),
					radius * 0.45,
					Enum.Material.Slate
				)
				table.insert(crest, { p = p, top = top, y = y })
			end
		end
		return crest, forward, side, high
	end

	-- Scrap pushed into the berm: plates and girders sticking out of its flank, a slab or two on its crest.
	local function scrap(crest, forward, side, high)
		for _ = 1, random:NextInteger(3, 5) do
			local c = crest[random:NextInteger(1, #crest)]
			local flank = if random:NextNumber() < 0.5 then 1 else -1
			local p = c.p + side * flank * random:NextNumber(high * 0.5, high * 1.0)
			local world = middle * Vector3.new(p.X, 0, p.Y)
			local y = ground(p.X, p.Y) or c.y
			local yaw = math.atan2(forward.Y, forward.X)
			local name = if random:NextNumber() < 0.6 then "Armor" else "Slab"
			local long, tall = random:NextNumber(70, 120), random:NextNumber(50, 90)
			put(
				name,
				Vector3.new(long, if name == "Armor" then 12 else 24, tall),
				CFrame.new(world.X, y + tall * 0.3, world.Z)
					* CFrame.Angles(0, -yaw + random:NextNumber(-0.4, 0.4), 0)
					* CFrame.Angles(math.pi / 2 - flank * random:NextNumber(0.3, 0.7), 0, 0)
			)
		end
		for _ = 1, random:NextInteger(1, 3) do
			local c = crest[random:NextInteger(1, #crest)]
			local world = middle * Vector3.new(c.p.X, 0, c.p.Y)
			local s = random:NextNumber(50, 90)
			put(
				if random:NextNumber() < 0.5 then "Girder" else "Beam",
				Vector3.new(s, s * 0.35, s * 0.45),
				CFrame.new(world.X, c.top - 4, world.Z)
					* CFrame.Angles(
						random:NextNumber(-0.5, 0.5),
						random:NextNumber(0, 2 * math.pi),
						random:NextNumber(-0.6, 0.6)
					)
			)
		end
	end

	-- Props. Each builder stands a prop on the ground at `at`, facing `yaw`.
	local props = root:FindFirstChild("Props") or Instance.new("Folder")
	props.Name = "Props"
	props.Parent = root
	local build = {}
	-- Crushed cars stacked into a tower, each block a little off the one under it.
	function build.stack(at)
		local y, tall = 0, random:NextInteger(3, 6)
		local w = random:NextNumber(40, 55)
		for i = 1, tall do
			local h = random:NextNumber(18, 26)
			put(
				if random:NextNumber() < 0.6 then "Chunk" else "Slab",
				Vector3.new(w * random:NextNumber(0.85, 1.05), h, w * random:NextNumber(0.55, 0.7)),
				at
					* CFrame.new(random:NextNumber(-6, 6), y + h / 2, random:NextNumber(-6, 6))
					* CFrame.Angles(
						random:NextNumber(-0.06, 0.06),
						random:NextNumber(-0.5, 0.5),
						random:NextNumber(-0.06, 0.06)
					)
			)
			y += h * 0.95
		end
	end
	-- A bent pylon: a tall beam leaning a little, with a girder arm and a torn sheet hanging off it.
	function build.pylon(at)
		local tall = random:NextNumber(120, 190)
		local lean = CFrame.Angles(random:NextNumber(-0.12, 0.12), 0, random:NextNumber(-0.12, 0.12))
		put(
			"Beam",
			Vector3.new(tall, 16, 18),
			at * lean * CFrame.new(0, tall / 2 - 8, 0) * CFrame.Angles(0, 0, math.pi / 2)
		)
		local arm = random:NextNumber(50, 90)
		put(
			"Girder",
			Vector3.new(arm, arm * 0.3, arm * 0.35),
			at
				* lean
				* CFrame.new(arm * 0.3, tall * random:NextNumber(0.75, 0.92), 0)
				* CFrame.Angles(0, 0, random:NextNumber(-0.4, 0.2))
		)
		if random:NextNumber() < 0.6 then
			local s = random:NextNumber(30, 45)
			put(
				if random:NextNumber() < 0.5 then "SheetA" else "SheetB",
				Vector3.new(s, s * 0.25, s * 0.6),
				at
					* lean
					* CFrame.new(arm * 0.5, tall * 0.65, 0)
					* CFrame.Angles(math.pi / 2, random:NextNumber(-0.4, 0.4), 0)
			)
		end
		put("Lump", Vector3.new(40, 22, 34), at * CFrame.new(0, 6, 0) * CFrame.Angles(0, random:NextNumber(0, 6), 0))
	end
	-- An upright pipe or chimney with a drum collar at its foot.
	function build.chimney(at)
		local tall, across = random:NextNumber(100, 170), random:NextNumber(24, 38)
		local lean = CFrame.Angles(random:NextNumber(-0.08, 0.08), 0, random:NextNumber(-0.08, 0.08))
		put(
			"Pipe",
			Vector3.new(tall, across, across),
			at * lean * CFrame.new(0, tall / 2 - 10, 0) * CFrame.Angles(0, 0, math.pi / 2)
		)
		put("Drum", Vector3.new(across * 1.7, across * 0.9, across * 1.7), at * CFrame.new(0, across * 0.3, 0))
	end
	-- Pylons are a quarter: more of them read as a forest of posts (seen in Studio on 2026-12-21).
	local KINDS = { "stack", "stack", "pylon", "chimney" }
	if stage == "fill" then
		-- Second pass, on top of the first: props in what is still open, closer to the lift pads and the wall than the
		-- first pass went, so a lift doesn't open onto bare ground. The pads themselves stay clear.
		local added = 0
		for _, c in cells do
			if c.open and c.open >= OPEN_DIRECTIONS and c.p.Magnitude < apothem - FILL_WALL then
				local free = not underCrane(c.p)
				for _, s in sites do
					if (s - c.p).Magnitude < SITE_CLEAR then
						free = false
					end
				end
				for _, s in pads do
					if (s - c.p).Magnitude < FILL_PAD then
						free = false
					end
				end
				for _ = 1, 2 do
					local p = c.p + Vector2.new(random:NextNumber(-45, 45), random:NextNumber(-45, 45))
					local y = free and ground(p.X, p.Y)
					if y and random:NextNumber() < 0.6 then
						cluster = Instance.new("Model")
						local world = middle * Vector3.new(p.X, 0, p.Y)
						local kind = KINDS[random:NextInteger(1, #KINDS)]
						build[kind](
							CFrame.new(world.X, y - 4, world.Z) * CFrame.Angles(0, random:NextNumber(0, 2 * math.pi), 0)
						)
						cluster.Name = kind
						cluster.Parent = props
						added += 1
					end
				end
			end
		end
		for _, c in cells do
			c.open = openness(c.p.X, c.p.Y)
		end
		return string.format("fill: %.0f%% -> %.0f%% with %d more props", before * 100, share() * 100, added)
	end
	local propCount = 0
	local offset = random:NextNumber(0, 1000)
	for x = -reach, reach, PROP_STEP do
		for z = -reach, reach, PROP_STEP do
			local p = Vector2.new(x + random:NextNumber(-25, 25), z + random:NextNumber(-25, 25))
			if p.Magnitude < apothem - WALL_CLEAR and allowed(p) then
				local grove = math.clamp(math.noise(p.X / GROVE, p.Y / GROVE, offset) * 1.6 + 0.5, 0, 1)
				local c = byKey[key(p.X, p.Y)]
				local open = if c and c.open then c.open / DIRECTIONS else 0
				local near = false
				for _, s in sites do
					if (s - p).Magnitude < SITE_CLEAR + PROP_CLEAR then
						near = true
					end
				end
				if not near and random:NextNumber() < THIN + (THICK - THIN) * grove ^ 2 + OPEN_BOOST * open ^ 2 then
					local y = ground(p.X, p.Y)
					if y then
						cluster = Instance.new("Model")
						cluster.Name = "Prop"
						local world = middle * Vector3.new(p.X, 0, p.Y)
						local kind = KINDS[random:NextInteger(1, #KINDS)]
						build[kind](
							CFrame.new(world.X, y - 4, world.Z) * CFrame.Angles(0, random:NextNumber(0, 2 * math.pi), 0)
						)
						cluster.Name = kind
						cluster.Parent = props
						propCount += 1
					end
				end
			end
		end
		task.wait()
	end
	if stage == "props" then
		return string.format("before %.0f%%, %d props", before * 100, propCount)
	end
	for _, c in cells do
		c.open = openness(c.p.X, c.p.Y)
	end
	local afterProps = share()

	local placed = 0
	while share() > TARGET and placed < MAX_SITES do
		-- The most open allowed cell, by its own openness and its neighbors'.
		local best, bestScore = nil, -1
		for _, c in cells do
			if c.open and c.open >= OPEN_DIRECTIONS and allowed(c.p) then
				local score = 0
				for _, d in around(c.p, 260) do
					score += d.open or 0
				end
				if score > bestScore then
					best, bestScore = c, score
				end
			end
		end
		if not best then
			break
		end
		cluster = Instance.new("Model")
		cluster.Name = "Berm"
		-- The ridge runs across the direction that sees farthest, so it blocks that sightline.
		local yaw, far = 0, -1
		for i = 0, 7 do
			local a = i / 8 * math.pi
			local y = ground(best.p.X, best.p.Y)
			local eye = middle * Vector3.new(best.p.X, 0, best.p.Y)
			local hit = workspace:Raycast(
				Vector3.new(eye.X, y + EYE, eye.Z),
				Vector3.new(math.cos(a), 0, math.sin(a)) * 1500,
				sight
			)
			local d = hit and hit.Distance or 1500
			if d > far then
				yaw, far = a + math.pi / 2, d
			end
		end
		local crest, forward, side, high = berm(best.p, yaw)
		if #crest > 0 then
			scrap(crest, forward, side, high)
		end
		cluster.Parent = root
		table.insert(berms, best.p)
		placed += 1
		for _, c in around(best.p, FAR + 200) do
			c.open = openness(c.p.X, c.p.Y)
		end
		task.wait()
	end
	return string.format(
		"open share %.0f%%, %.0f%% after %d props, %.0f%% after %d berms",
		before * 100,
		afterProps * 100,
		propCount,
		share() * 100,
		placed
	)
end
