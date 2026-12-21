--!nocheck
-- Fills the open ground between the arena's 16 module sites with cover, so no stretch of the arena is bare.
--
-- Run it in Studio after pieces.luau has uploaded the pieces: `require(...)(seed)`. It replaces SoloYard.Arena.Dressing
-- with clusters made of the same modeled pieces as the modules: scrap heaps (low cover), toppled wreck walls (cover tall
-- enough to hide a mech), half-buried pipe runs, standing girder frames, tire and barrel piles, and giant buried wheels.
-- About one spot in four stays open, for the lifts and for ramming. The clusters stay away from the module sites, the
-- hangar windows and steep slopes. The look of each cluster is Claude's choice, for Danny's agent to judge.

local AssetService = game:GetService("AssetService")

-- Cluster spots sit on a jittered grid this far apart, so from any open place cover is a few seconds' drive away.
local SPACING = 185
-- No cluster within this distance of a module site's middle, or of the arena's wall.
local SITE_CLEAR = 430
local WALL_CLEAR = 380
-- Lift pads: level squares of terrain spread evenly over the arena, so 32 lifts can come up far apart. The terrain's
-- level places otherwise bunch up on the mesas. A pad goes on the flattest ground near each point of a grid this far
-- apart, and cover stays off it.
local PAD_GRID = 500
local PAD_SIZE = 200
local PAD_FROM_WALL = 760
local PAD_STEEP = 110
-- Around each pad the ground eases from the pad's height back to its own over this many studs, so no pad shows a ledge.
local PAD_BLEND = 110
local BLEND_CELL = 8
-- Share of spots left open.
local OPEN = 0.25
-- Steepest ground a cluster stands on, as the height change over SAMPLE studs.
local SAMPLE = 60
local STEEP = 40
-- Small scrap strewn over all the open ground, so it reads as a junkyard from the cockpit. Mechs drive through it.
local LITTER = 4500
local LITTER_KINDS = { "SheetA", "SheetB", "SheetA", "Barrel", "Girder", "Lump", "Tire", "Pipe" }

local KINDS = {
	{ name = "heap", weight = 34 },
	{ name = "wall", weight = 20 },
	{ name = "pipes", weight = 14 },
	{ name = "frame", weight = 10 },
	{ name = "tires", weight = 16 },
	{ name = "wheel", weight = 6 },
}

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

-- The colors and materials the modules already use, most common first, so the fill matches them.
local function palette(layout)
	local counts = {}
	for _, d in layout:GetDescendants() do
		if d:IsA("MeshPart") and d:GetAttribute("YardPiece") and d.Size.Magnitude > 20 then
			local key = d.Material.Name .. "|" .. d.Color:ToHex()
			counts[key] = (counts[key] or 0) + d.Size.Magnitude
		end
	end
	local list = {}
	for key, weight in counts do
		table.insert(list, { key = key, weight = weight })
	end
	table.sort(list, function(a, b)
		return a.weight > b.weight
	end)
	local out = {}
	for i = 1, math.min(10, #list) do
		local material, hex = string.match(list[i].key, "^(.-)|(.*)$")
		table.insert(out, { material = Enum.Material[material], color = Color3.fromHex(hex) })
	end
	return out
end

return function(seed)
	local yard = workspace.SoloYard
	local arena = yard.Arena
	local middle = yard:GetPivot()
	local apothem = yard:GetAttribute("ArenaApothem")
	local random = Random.new(seed or 1)
	local piece = templates()
	local colors = palette(arena.Layout)
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	rays.FilterDescendantsInstances = { workspace.Terrain }

	local old = arena:FindFirstChild("Dressing")
	if old then
		old:Destroy()
	end
	local root = Instance.new("Folder")
	root.Name = "Dressing"

	local sites = {}
	for _, slot in arena.ModuleSlots:GetChildren() do
		table.insert(sites, middle:PointToObjectSpace(slot.Position))
	end

	local function ground(x, z)
		local hit = workspace:Raycast(middle * Vector3.new(x, 2000, z), Vector3.new(0, -4000, 0), rays)
		return hit and hit.Position.Y, hit and hit.Normal
	end

	local function paint(part, rusty)
		local pick = colors[random:NextInteger(1, if rusty then #colors else math.min(4, #colors))]
		part.Color = pick.color
		part.Material = pick.material
	end

	-- Flattens the ground for the lifts first, so the cover can keep off it.
	local pads = {}
	local terrain = workspace.Terrain
	local padReach = apothem - PAD_FROM_WALL
	local function nearSite(x, z, distance)
		for _, site in sites do
			if (Vector2.new(site.X, site.Z) - Vector2.new(x, z)).Magnitude < distance then
				return true
			end
		end
		return false
	end
	for gridRow = -10, 10 do
		for gridColumn = -10, 10 do
			local px = (gridColumn + (gridRow % 2) * 0.5) * PAD_GRID
			local pz = gridRow * PAD_GRID * 0.866
			if px * px + pz * pz > padReach * padReach or nearSite(px, pz, SITE_CLEAR + 40) then
				continue
			end
			local best, bestSpread, bestHeight = nil, math.huge, 0
			for _ = 1, 12 do
				local a, r = random:NextNumber(0, 2 * math.pi), random:NextNumber(0, 70)
				local x, z = px + math.cos(a) * r, pz + math.sin(a) * r
				local heights = {}
				for i = -2, 2 do
					for j = -2, 2 do
						local y = ground(x + i * PAD_SIZE / 4, z + j * PAD_SIZE / 4)
						table.insert(heights, y or -math.huge)
					end
				end
				table.sort(heights)
				local spread = heights[#heights] - heights[1]
				if spread < bestSpread and not nearSite(x, z, SITE_CLEAR) then
					best, bestSpread, bestHeight = Vector2.new(x, z), spread, heights[13]
				end
			end
			if best and bestSpread <= PAD_STEEP then
				local at = middle * CFrame.new(best.X, 0, best.Y)
				terrain:FillBlock(
					CFrame.new(at.X, bestHeight + 200, at.Z),
					Vector3.new(PAD_SIZE, 400, PAD_SIZE),
					Enum.Material.Air
				)
				terrain:FillBlock(
					CFrame.new(at.X, bestHeight - 40, at.Z),
					Vector3.new(PAD_SIZE, 80, PAD_SIZE),
					Enum.Material.Ground
				)
				for x = -PAD_SIZE / 2 - PAD_BLEND, PAD_SIZE / 2 + PAD_BLEND, BLEND_CELL do
					for z = -PAD_SIZE / 2 - PAD_BLEND, PAD_SIZE / 2 + PAD_BLEND, BLEND_CELL do
						local beyond = math.max(math.abs(x), math.abs(z)) - PAD_SIZE / 2
						local now = beyond > 0 and ground(best.X + x, best.Y + z)
						if now then
							local t = math.clamp(beyond / PAD_BLEND, 0, 1)
							local target = bestHeight + (now - bestHeight) * t * t * (3 - 2 * t)
							local column = middle * CFrame.new(best.X + x, 0, best.Y + z)
							if target > now + 1 then
								terrain:FillBlock(
									CFrame.new(column.X, (target + now) / 2 - 4, column.Z),
									Vector3.new(BLEND_CELL, target - now + 8, BLEND_CELL),
									Enum.Material.Ground
								)
							elseif target < now - 1 then
								terrain:FillBlock(
									CFrame.new(column.X, (target + now) / 2 + 20, column.Z),
									Vector3.new(BLEND_CELL, now - target + 40, BLEND_CELL),
									Enum.Material.Air
								)
							end
						end
					end
				end
				table.insert(pads, best)
				-- LiftSites tries a tagged part's square exactly, which random search would rarely hit.
				local mark = Instance.new("Part")
				mark.Name = "LiftPad"
				mark.Anchored = true
				mark.Transparency = 1
				mark.CanCollide = false
				mark.CanQuery = false
				mark.CanTouch = false
				mark.Size = Vector3.new(PAD_SIZE, 1, PAD_SIZE)
				mark.CFrame = CFrame.new(at.X, bestHeight - 2, at.Z)
				mark:AddTag("LiftPad")
				mark.Parent = root
			end
		end
	end
	local function onPad(x, z, distance)
		for _, pad in pads do
			if (pad - Vector2.new(x, z)).Magnitude < distance then
				return true
			end
		end
		return false
	end

	local count = 0
	local function put(cluster, name, size, frame)
		local part = piece(name):Clone()
		part.Name = name
		part.Size = size
		part.CFrame = frame
		part.Anchored = true
		part:SetAttribute("YardPiece", name)
		paint(part, true)
		part.Parent = cluster
		count += 1
		return part
	end

	-- Every builder gets the ground point, the ground's up direction and a random facing, in world space.
	local function tilt(normal, yaw)
		local up = normal:Lerp(Vector3.yAxis, 0.5).Unit
		local look = (CFrame.Angles(0, yaw, 0).LookVector - up * CFrame.Angles(0, yaw, 0).LookVector:Dot(up)).Unit
		return CFrame.lookAt(Vector3.zero, look, up)
	end
	local function jitter(amount)
		return CFrame.Angles(
			random:NextNumber(-amount, amount),
			random:NextNumber(0, 2 * math.pi),
			random:NextNumber(-amount, amount)
		)
	end

	local build = {}
	-- A mound of torn sheets, girders, crushed lumps and barrels: low cover a mech can climb.
	function build.heap(cluster, at, base)
		local wide = random:NextNumber(70, 130)
		local high = random:NextNumber(30, 60)
		put(
			cluster,
			"Lump",
			Vector3.new(wide, high, wide * 0.8),
			at * base * CFrame.new(0, high * 0.25, 0) * jitter(0.2)
		)
		for _ = 1, random:NextInteger(6, 11) do
			local r, a = random:NextNumber(0, wide * 0.55), random:NextNumber(0, 2 * math.pi)
			local offset = CFrame.new(math.cos(a) * r, random:NextNumber(0, high * 0.7), math.sin(a) * r)
			local roll = random:NextNumber()
			if roll < 0.45 then
				local name = if random:NextNumber() < 0.5 then "SheetA" else "SheetB"
				local s = random:NextNumber(30, 55)
				put(cluster, name, Vector3.new(s, s * 0.25, s * 0.6), at * base * offset * jitter(0.9))
			elseif roll < 0.7 then
				local s = random:NextNumber(40, 75)
				put(cluster, "Girder", Vector3.new(s, s * 0.38, s * 0.5), at * base * offset * jitter(0.7))
			elseif roll < 0.88 then
				local s = random:NextNumber(14, 24)
				put(cluster, "Barrel", Vector3.new(s * 1.15, s, s), at * base * offset * jitter(1.5))
			else
				local s = random:NextNumber(25, 40)
				put(cluster, "Lump", Vector3.new(s, s * 0.85, s * 0.8), at * base * offset * jitter(1))
			end
		end
	end
	-- Two or three big plates and a slab tipped against each other: cover tall enough to hide a mech.
	function build.wall(cluster, at, base)
		local long = random:NextNumber(110, 170)
		local high = random:NextNumber(90, 140)
		for i = 1, random:NextInteger(2, 3) do
			local name = if random:NextNumber() < 0.6 then "Armor" else "Slab"
			local thick = if name == "Armor" then random:NextNumber(10, 16) else random:NextNumber(22, 32)
			local lean = random:NextNumber(-0.35, 0.35)
			put(
				cluster,
				name,
				Vector3.new(long * random:NextNumber(0.7, 1), thick, high * random:NextNumber(0.75, 1)),
				at
					* base
					* CFrame.new((i - 2) * long * 0.35, high * 0.38, (i - 2) * random:NextNumber(10, 30))
					* CFrame.Angles(math.pi / 2 + lean, random:NextNumber(-0.3, 0.3), 0)
			)
		end
		put(
			cluster,
			"Beam",
			Vector3.new(long * 0.9, 18, 22),
			at * base * CFrame.new(0, 10, random:NextNumber(25, 40)) * CFrame.Angles(0, random:NextNumber(-0.3, 0.3), 0)
		)
	end
	-- Two to four giant pipes lying half sunk in the ground: long, low cover.
	function build.pipes(cluster, at, base)
		local across = random:NextNumber(26, 42)
		for i = 1, random:NextInteger(2, 4) do
			local length = random:NextNumber(110, 220)
			put(
				cluster,
				if random:NextNumber() < 0.75 then "Pipe" else "Rod",
				Vector3.new(length, across, across),
				at
					* base
					* CFrame.new(random:NextNumber(-30, 30), across * 0.18, (i - 2) * across * 1.4)
					* CFrame.Angles(0, random:NextNumber(-0.25, 0.25), random:NextNumber(-0.06, 0.06))
			)
		end
	end
	-- The stumps of a gantry: standing beams with a crossbeam, some of it fallen.
	function build.frame(cluster, at, base)
		local high = random:NextNumber(110, 170)
		local span = random:NextNumber(80, 130)
		for _, side in { -1, 1 } do
			local h = high * random:NextNumber(0.6, 1)
			put(
				cluster,
				"Beam",
				Vector3.new(h, 18, 22),
				at
					* base
					* CFrame.new(side * span / 2, h / 2 - 4, 0)
					* CFrame.Angles(0, 0, math.pi / 2 + random:NextNumber(-0.08, 0.08))
			)
		end
		put(
			cluster,
			"Girder",
			Vector3.new(span * 1.2, 28, 34),
			at
				* base
				* CFrame.new(0, high * random:NextNumber(0.5, 0.8), 0)
				* CFrame.Angles(0, 0, random:NextNumber(-0.4, 0.4))
		)
		put(
			cluster,
			"Girder",
			Vector3.new(span, 24, 30),
			at * base * CFrame.new(random:NextNumber(-20, 20), 8, random:NextNumber(30, 50)) * jitter(0.15)
		)
	end
	-- A pile of giant tires and barrels.
	function build.tires(cluster, at, base)
		local size = random:NextNumber(32, 46)
		for i = 1, random:NextInteger(3, 6) do
			local stacked = i > 2 and random:NextNumber() < 0.6
			local offset = CFrame.new(
				random:NextNumber(-size, size),
				if stacked then size * 0.45 else size * 0.15,
				random:NextNumber(-size, size)
			)
			put(
				cluster,
				"Tire",
				Vector3.new(size / 3, size, size),
				at
					* base
					* offset
					* CFrame.Angles(0, random:NextNumber(0, 6.3), math.pi / 2 + random:NextNumber(-0.25, 0.25))
			)
		end
		for _ = 1, random:NextInteger(2, 4) do
			local s = random:NextNumber(16, 24)
			put(
				cluster,
				"Barrel",
				Vector3.new(s * 1.15, s, s),
				at
					* base
					* CFrame.new(
						random:NextNumber(-size * 1.5, size * 1.5),
						s / 2,
						random:NextNumber(-size * 1.5, size * 1.5)
					)
					* jitter(1.5)
			)
		end
	end
	-- A huge wheel sunk on its edge, a landmark seen from far off.
	function build.wheel(cluster, at, base)
		local across = random:NextNumber(130, 190)
		put(
			cluster,
			"Disc",
			Vector3.new(across * 0.25, across, across),
			at
				* base
				* CFrame.new(0, across * 0.32, 0)
				* CFrame.Angles(random:NextNumber(-0.25, 0.25), 0, random:NextNumber(-0.15, 0.15))
		)
		build.heap(cluster, at * CFrame.new(across * 0.4, 0, 0), base)
	end

	local total = 0
	for _, kind in KINDS do
		total += kind.weight
	end
	local function pickKind()
		local roll = random:NextNumber(0, total)
		for _, kind in KINDS do
			roll -= kind.weight
			if roll <= 0 then
				return kind.name
			end
		end
		return KINDS[1].name
	end

	local reach = apothem - WALL_CLEAR
	local clusters = 0
	for column = -reach, reach, SPACING do
		for row = -reach, reach, SPACING do
			local x = column + random:NextNumber(-SPACING * 0.4, SPACING * 0.4)
			local z = row + random:NextNumber(-SPACING * 0.4, SPACING * 0.4)
			local kind = pickKind()
			local open = random:NextNumber() < OPEN
			if open or x * x + z * z > reach * reach or onPad(x, z, PAD_SIZE * 0.75 + 90) then
				continue
			end
			local blocked = false
			for _, site in sites do
				if (Vector2.new(site.X, site.Z) - Vector2.new(x, z)).Magnitude < SITE_CLEAR then
					blocked = true
					break
				end
			end
			local y, normal = ground(x, z)
			if blocked or not y then
				continue
			end
			local east, north = ground(x + SAMPLE, z), ground(x, z + SAMPLE)
			if not east or not north or math.abs(east - y) > STEEP or math.abs(north - y) > STEEP then
				continue
			end
			local cluster = Instance.new("Model")
			cluster.Name = kind
			local at =
				CFrame.new((middle * CFrame.new(x, 0, z)).Position.X, y, (middle * CFrame.new(x, 0, z)).Position.Z)
			build[kind](cluster, at, tilt(normal, random:NextNumber(0, 2 * math.pi)))
			cluster.Parent = root
			clusters += 1
			if clusters % 40 == 0 then
				task.wait()
			end
		end
	end
	local strewn = 0
	for _ = 1, LITTER do
		local a, r = random:NextNumber(0, 2 * math.pi), math.sqrt(random:NextNumber()) * reach
		local x, z = math.cos(a) * r, math.sin(a) * r
		local clear = true
		for _, site in sites do
			if (Vector2.new(site.X, site.Z) - Vector2.new(x, z)).Magnitude < SITE_CLEAR - 60 then
				clear = false
				break
			end
		end
		local y = clear and not onPad(x, z, PAD_SIZE * 0.75) and ground(x, z)
		if y then
			local name = LITTER_KINDS[random:NextInteger(1, #LITTER_KINDS)]
			local s = random:NextNumber(14, 40)
			local size = if name == "Tire"
				then Vector3.new(s / 3, s, s)
				elseif name == "Barrel" then Vector3.new(s * 0.7, s * 0.6, s * 0.6)
				elseif name == "Pipe" then Vector3.new(s * 1.6, s * 0.4, s * 0.4)
				else Vector3.new(s, s * 0.3, s * 0.6)
			local world = middle * CFrame.new(x, 0, z)
			local part = put(root, name, size, CFrame.new(world.X, y + size.Y * 0.15, world.Z) * jitter(0.5))
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
			strewn += 1
		end
		if strewn % 300 == 0 then
			task.wait()
		end
	end
	root.Parent = arena
	return `{#pads} lift pads, {clusters} clusters, {count} pieces, {strewn} of them small litter`
end
