--!strict
--!native
-- The place where the crate film plays, high above the arena and only on this device: a hollow of ground with a crater, heaps
-- of scrap, three cranes, a dark ring wall, a copy of the dome and a painted night sky. `prepare` does the slow work early.
local ContentProvider = game:GetService("ContentProvider")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local PartBlock = require(Shared:WaitForChild("PartBlock"))
local FilmPictures = require(script.Parent:WaitForChild("FilmPictures"))

export type Stage = {
	frame: CFrame, -- the middle of the crater's ground. Its look direction (-Z) points toward the moon
	hit: CFrame, -- middle of the pane of the dome that the crate breaks. LookVector points OUT of the dome
	folder: Folder, -- everything of the stage that shows stands in here
	at: (x: number, y: number, z: number) -> Vector3, -- a point of the stage
	stand: (x: number, z: number, up: number?) -> Vector3, -- the same on its ground
	sky: (name: SkyName) -> (), -- High is far above the clouds, Night is over the arena
	tune: (stops: number, moon: number) -> (), -- how much brighter the whole picture is, in stops, and the share of moonlight
	ribs: (isShown: boolean) -> (), -- the lines of the dome
	crater: () -> (), -- opens the crater. Until then the ground is whole
	destroy: () -> (), -- everything back to how it was, also after an error or a skip
}

local FilmStage = {}

local V, CF, turned = Vector3.new, CFrame.new, CFrame.Angles
local hex = Color3.fromHex

local HEIGHT = 8000
-- The ground, in cells of 4 studs: a square of tiles from -HALF to HALF, between LOW and TOP around HEIGHT.
local CELL, TILE, HALF, LOW, TOP = 4, 32, 512, -48, 128
local LAYERS = (TOP - LOW) // CELL
-- When the light of the moon shines.
local CLOCK = 7.95
-- How bright the moon shines.
local MOON = 2.6
-- The colors of the night over the arena: in the shade, outdoors, and what the moon adds.
local AMBIENT, OUTDOOR, SHIFT = hex("1B2542"), hex("26345C"), hex("3C5CB0")
-- How see-through the lines of the dome are.
local RIBS = 0.7
-- How long `prepare` works before it waits for the next frame, in seconds. One job more may run over it.
local SLICE = 0.0015
-- Pieces of scrap, how many of them a light film has, and between which distances from the crater they lie.
local SCRAP, LIGHT_SCRAP, NEAR, FAR, LARGEST = 260, 110, 100, 480, 38
-- Where the camera stands, seen from above. No scrap between these and the crater.
local EYES =
	{ Vector2.new(-44, 266), Vector2.new(-14, 244), Vector2.new(-46, 92), Vector2.new(-30, 120), Vector2.new(0, 62) }
-- Where mechs walk and stand: no scrap this near to these ways and places.
local CLEAR = 62
local WAYS = {
	{ from = Vector2.new(0, 60), to = Vector2.new(10, 330) },
	{ from = Vector2.new(-60, 150), to = Vector2.new(-140, 400) },
	{ from = Vector2.new(60, 150), to = Vector2.new(160, 394) },
}
local SPOTS = {
	Vector2.new(190, -235),
	Vector2.new(-118, -250),
	Vector2.new(70, -330),
}
-- Parts that lie in the scrap, clear of where mechs walk.
local LOST = {
	{ id = "SiegeLeg", x = -190, z = 20 },
	{ id = "MilitaryCannon", x = 175, z = -45 },
	{ id = "ColossusFist", x = -128, z = 62 },
	{ id = "SiegeFlak", x = 180, z = 60 },
	{ id = "WarlordReverseLeg", x = -30, z = -125 },
	{ id = "ColossusShield", x = 150, z = 8 },
	{ id = "SiegeQuadLeg", x = -170, z = -30 },
	{ id = "MilitaryFlak", x = 10, z = -125 },
}
local CRANES = {
	{ name = "Crane1", x = -620, z = -600, turn = 3.5 },
	{ name = "Crane4", x = 620, z = -700, turn = 2.4 },
}
local ARENA_SKY = { "YardSky", "YardAir", "YardGrade" }

-- ---------- work in small pieces

local jobs: { () -> () } = {}
local function runJob()
	local job = table.remove(jobs, 1)
	if job then
		job()
	end
end

-- ---------- where everything is

local found: CFrame? = nil
-- The stage's frame. It looks toward the moon of its painted sky.
local function middle(): CFrame
	if found then
		return found
	end
	-- Only the engine knows where the light comes from at this hour. Nothing is drawn between these lines.
	local clock, latitude = Lighting.ClockTime, Lighting.GeographicLatitude
	Lighting.ClockTime, Lighting.GeographicLatitude = CLOCK, 0
	local sun = Lighting:GetSunDirection()
	Lighting.ClockTime, Lighting.GeographicLatitude = clock, latitude
	-- On the painting the moon hangs this far to the right of the middle.
	local way = turned(0, math.atan2(0.42, 1), 0) * V(sun.X, 0, sun.Z).Unit
	local frame = CFrame.lookAlong(V(0, HEIGHT, 0), way.Unit)
	found = frame
	return frame
end

local function at(x: number, y: number, z: number): Vector3
	return (middle() * CF(x, y, z)).Position
end

-- How high the ground is: a hollow in the yard with heaps around it, and the crater in its middle once it is there.
local function height(x: number, z: number, isWhole: boolean?): number
	local far, a = math.sqrt(x * x + z * z), math.atan2(x, -z)
	local y = 9 * math.noise(x / 170, z / 170, 3)
		+ 4 * math.noise(x / 52, z / 52, 8)
		+ 1.6 * math.noise(x / 17, z / 17, 1)
	local front = 0.5 + 0.5 * math.cos(a)
	y += (24 + 62 * front) * math.exp(-((far - 370) / 105) ^ 2) * (0.85 + 0.5 * math.noise(
		math.sin(a) * 2.2,
		math.cos(a) * 2.2,
		5
	))
	if isWhole then
		return y
	end
	local jag = 1 + 0.14 * math.noise(math.sin(a) * 3, math.cos(a) * 3, 9)
	local q = far / (62 * jag)
	if q < 1 then
		y = y * q * q - 25 * (1 - q ^ 2.4)
	end
	y += (12 + 5 * math.noise(math.sin(a) * 6, math.cos(a) * 6, 2)) * math.exp(-((far / jag - 72) / 13) ^ 2)
	y += 4 * math.max(0, math.noise(math.sin(a) * 9, math.cos(a) * 9, 4)) * math.exp(-math.max(far - 72, 0) / 70)
	return y
end

local function stand(x: number, z: number, up: number?): Vector3
	return at(x, height(x, z) + (up or 0), z)
end

-- ---------- the ground

-- `whole` is how a tile looks before the crate hits it. Only the four around the middle change.
type Tile = { region: TerrainRegion, whole: TerrainRegion?, corner: Vector3int16 }
local tiles: { Tile } = {}

-- Works out one tile. A second job writes it, keeps a copy and clears it in the same frame, so nobody ever sees it.
local function planTile(
	x: number,
	z: number,
	isWhole: boolean,
	keep: (region: TerrainRegion, corner: Vector3int16) -> ()
)
	local materials: { { { Enum.Material } } } = {}
	local fills: { { { number } } } = {}
	table.insert(jobs, function()
		local frame = middle()
		for i = 1, TILE do
			local columns: { { Enum.Material } }, amounts: { { number } } = {}, {}
			materials[i], fills[i] = columns, amounts
			for j = 1, LAYERS do
				columns[j] = table.create(TILE, Enum.Material.Air)
				amounts[j] = table.create(TILE, 0)
			end
			for k = 1, TILE do
				local own = frame:PointToObjectSpace(V(x + (i - 0.5) * CELL, HEIGHT, z + (k - 0.5) * CELL))
				local y = height(own.X, own.Z, isWhole)
				for j = 1, LAYERS do
					local fill = math.clamp((y - (LOW + (j - 1) * CELL)) / CELL, 0, 1)
					if fill == 0 then
						break
					end
					materials[i][j][k], fills[i][j][k] = Enum.Material.Ground, fill
				end
			end
		end
	end)
	table.insert(jobs, function()
		local terrain = workspace.Terrain
		local from = V(x, HEIGHT + LOW, z)
		local region = Region3.new(from, from + V(TILE * CELL, TOP - LOW, TILE * CELL))
		terrain:WriteVoxels(region, CELL, materials, fills)
		local corner = Vector3int16.new(x // CELL, (HEIGHT + LOW) // CELL, z // CELL)
		local last = Vector3int16.new(corner.X + TILE - 1, corner.Y + LAYERS - 1, corner.Z + TILE - 1)
		local copy = terrain:CopyRegion(Region3int16.new(corner, last))
		terrain:FillRegion(region, CELL, Enum.Material.Air)
		keep(copy, corner)
	end)
end

local planned = false
local function planGround()
	if planned then
		return
	end
	planned = true
	for x = -HALF, HALF - 1, TILE * CELL do
		for z = -HALF, HALF - 1, TILE * CELL do
			local whole: TerrainRegion? = nil
			if math.max(math.abs(x + TILE * CELL / 2), math.abs(z + TILE * CELL / 2)) < TILE * CELL then
				planTile(x, z, true, function(region)
					whole = region
				end)
			end
			planTile(x, z, false, function(region, corner)
				table.insert(tiles, { region = region, whole = whole, corner = corner })
			end)
		end
	end
end

local function pasteGround()
	for _, tile in tiles do
		workspace.Terrain:PasteRegion(tile.whole or tile.region, tile.corner, true)
	end
end

local function openCrater()
	for _, tile in tiles do
		if tile.whole then
			workspace.Terrain:PasteRegion(tile.region, tile.corner, true)
		end
	end
end

local function clearGround()
	for _, tile in tiles do
		local from = V(tile.corner.X, tile.corner.Y, tile.corner.Z) * CELL
		local region = Region3.new(from, from + tile.region.SizeInCells * CELL)
		workspace.Terrain:FillRegion(region, CELL, Enum.Material.Air)
	end
end

-- ---------- wall, dome and heaps

-- What stands on the ground. It is kept for the next film.
type Scene = {
	root: Folder,
	more: Folder, -- the scrap that a light film leaves out
	lamps: { ParticleEmitter },
	hit: CFrame,
	ribs: { BasePart }, -- the lines of the dome
	isWhole: boolean, -- false if the dome or the scrap hadn't arrived yet
}
local scene: Scene? = nil
local standing: Stage? = nil

local function quiet(part: BasePart)
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
end

-- Broken things don't shine, or they draw the eye away from the crater.
local function putOut(part: BasePart)
	if part.Material == Enum.Material.Neon then
		part.Material, part.Color = Enum.Material.Metal, hex("1C212C")
	end
end

local function block(parent: Instance, size: Vector3, frame: CFrame, color: Color3, material: Enum.Material): Part
	local part = Instance.new("Part")
	quiet(part)
	part.CastShadow = false
	part.Size, part.CFrame, part.Color, part.Material = size, frame, color, material
	part.Parent = parent
	return part
end

-- A glow that hangs in the air. It has to be emitted again each time it comes back into the world.
local function glow(
	lamps: { ParticleEmitter },
	parent: Instance,
	where: Vector3,
	size: number,
	color: Color3,
	clear: number
)
	local holder = block(parent, Vector3.one, CF(where), color, Enum.Material.SmoothPlastic)
	holder.Transparency = 1
	local emitter = Instance.new("ParticleEmitter")
	emitter.Texture = FilmPictures.glow
	emitter.Rate = 0
	-- A particle lives 20 seconds at most. Slowed down, it outlasts every film.
	emitter.Lifetime = NumberRange.new(20)
	emitter.TimeScale = 0.02
	emitter.Speed = NumberRange.new(0)
	emitter.Size = NumberSequence.new(size)
	emitter.Color = ColorSequence.new(color)
	emitter.Transparency = NumberSequence.new(clear)
	emitter.LightEmission, emitter.LightInfluence = 1, 0
	emitter.LockedToPart = true
	emitter.Parent = holder
	table.insert(lamps, emitter)
end

-- The ring around the arena, far away: walls with the airlocks' windows, and floodlights on top.
local function buildWall(own: Scene)
	for i = 0, 21 do
		local frame = middle() * turned(0, i / 22 * math.pi * 2 + 0.07, 0) * CF(0, 0, -1500)
		local tall = 330 + (i * 37 % 5) * 26
		local root, metal = own.root, Enum.Material.Metal
		block(root, V(440, tall, 60), frame * CF(0, tall / 2 - 40, 0), hex("10151F"), metal)
		block(root, V(70, tall + 90, 90), frame * CF(210, tall / 2, 0), hex("0C1018"), metal)
		for w = -1, 1 do
			local window = frame * CF(w * 130, tall * 0.55, 31)
			block(root, V(84, 60, 4), window, hex("80CCD9"), Enum.Material.Neon).Transparency = 0.35
		end
		local lamp = (frame * CF(210, tall + 70, 40)).Position
		glow(own.lamps, root, lamp, 130, hex("CFE4FF"), 0.35)
		glow(own.lamps, root, lamp, 26, Color3.new(1, 1, 1), 0)
	end
end

-- A copy of the arena's dome, and the pane of it that the crate breaks.
local function buildDome(own: Scene)
	local frame = middle()
	local way = frame:VectorToWorldSpace(V(-0.36, 0.4, -0.84)).Unit
	-- Where the pane would be, if the dome weren't there.
	local hit = frame.Position + way * 3000
	local yard = workspace:FindFirstChild("SoloYard")
	local dome = yard and yard:FindFirstChild("Dome")
	local center = yard and yard:GetAttribute("Middle")
	if dome and dome:IsA("Model") and typeof(center) == "Vector3" then
		local copy = dome:Clone()
		local move = frame * CF(0, -60, -500) * CF(-center)
		local best = -math.huge
		for _, piece in copy:GetChildren() do
			if not piece:IsA("BasePart") then
				continue
			end
			piece.CFrame = move * piece.CFrame
			quiet(piece)
			if piece.Name == "Rib" then
				piece.Transparency = RIBS
				table.insert(own.ribs, piece)
			else
				local close = (piece.Position - frame.Position).Unit:Dot(way)
				if close > best then
					best, hit = close, piece.Position
				end
			end
		end
		copy.Parent = own.root
	else
		own.isWhole = false
	end
	own.hit = CFrame.lookAt(hit, frame.Position) * turned(0, math.pi, 0)
end

local function distance(point: Vector2, from: Vector2, to: Vector2): number
	local way = to - from
	local share = math.clamp((point - from):Dot(way) / way:Dot(way), 0, 1)
	return (point - from - way * share).Magnitude
end

local function inWalk(point: Vector2): boolean
	for _, way in WAYS do
		if distance(point, way.from, way.to) < CLEAR then
			return true
		end
	end
	for _, spot in SPOTS do
		if (point - spot).Magnitude < CLEAR then
			return true
		end
	end
	return false
end

-- Nothing right in front of a camera, or between it and the crater.
local function inView(point: Vector2, size: number): boolean
	for _, eye in EYES do
		-- 0 at the crater, 1 at the camera.
		local share = math.clamp(point:Dot(eye) / eye:Dot(eye), 0, 1)
		if (point - eye * share).Magnitude < 24 + size * 0.7 + 40 * share then
			return true
		end
	end
	return false
end

-- Plans the heaps in batches, so no frame has too much to do.
local function planHeaps(own: Scene)
	local random = Random.new(7)
	local folder = ReplicatedStorage:FindFirstChild("FilmYard")
	local scrap = folder and folder:FindFirstChild("Scrap")
	local kinds: { MeshPart } = {}
	for _, piece in if scrap then scrap:GetChildren() else {} do
		if piece:IsA("MeshPart") then
			table.insert(kinds, piece)
		end
	end
	-- The same order on every device, for the same heaps.
	table.sort(kinds, function(a: MeshPart, b: MeshPart): boolean
		return a.Name < b.Name
	end)
	if #kinds == 0 then
		own.isWhole = false
	end
	local placed, tries = 0, 0
	local function batch(count: number)
		while #kinds > 0 and placed < count and tries < SCRAP * 10 do
			tries += 1
			local a, far = random:NextNumber(0, math.pi * 2), NEAR + random:NextNumber() ^ 0.8 * (FAR - NEAR)
			local point = Vector2.new(math.sin(a) * far, -math.cos(a) * far)
			local size = random:NextNumber(0.3, 1) ^ 2 * LARGEST
			if inWalk(point) or inView(point, size) then
				continue
			end
			local piece = kinds[random:NextInteger(1, #kinds)]:Clone()
			quiet(piece)
			putOut(piece)
			piece.CastShadow = size > 12
			piece.Size *= size / math.max(piece.Size.X, piece.Size.Y, piece.Size.Z)
			piece.CFrame = CF(stand(point.X, point.Y, size * 0.1))
				* turned(random:NextNumber(0, 6.28), random:NextNumber(0, 6.28), random:NextNumber(0, 6.28))
			piece.Color = piece.Color:Lerp(hex("4A5266"), 0.35)
			placed += 1
			-- Spread evenly, so the first ones are enough for a light film.
			piece.Parent = if placed <= LIGHT_SCRAP then own.root else own.more
		end
	end
	for count = 20, SCRAP, 20 do
		table.insert(jobs, function()
			batch(count)
		end)
	end
end

local function addLost(own: Scene, index: number)
	local id, x, z = LOST[index].id, LOST[index].x, LOST[index].z
	local lean = Random.new(index)
	local frame = CF(stand(x, z, 5)) * turned(lean:NextNumber(-0.5, 0.5), index * 1.3, lean:NextNumber(-1.4, 1.4))
	-- A part that can't be built is only missing from the heaps.
	local worked, part = pcall(function(): BasePart
		return PartBlock.create(id, 1, frame)
	end)
	if not worked then
		return
	end
	quiet(part)
	for _, piece in part:GetDescendants() do
		if piece:IsA("BasePart") then
			quiet(piece)
			putOut(piece)
		end
	end
	part.Parent = own.root
end

local function addCrane(own: Scene, name: string, x: number, z: number, turn: number)
	local folder = ReplicatedStorage:FindFirstChild("FilmYard")
	local model = folder and folder:FindFirstChild(name)
	local copy = model and model:Clone()
	local slab = copy and copy:FindFirstChild("Slab")
	if not copy or not slab or not slab:IsA("BasePart") then
		return
	end
	local base = slab.CFrame
	local to = middle() * CF(x, 30, z) * turned(0, turn, 0)
	for _, piece in copy:GetDescendants() do
		if piece:IsA("BasePart") then
			piece.CFrame = to * base:ToObjectSpace(piece.CFrame)
			quiet(piece)
			piece.CastShadow = false
		end
	end
	copy.Parent = own.root
end

local function planScene()
	-- A stage that stands keeps what it has.
	if standing then
		return
	end
	if scene then
		if scene.isWhole or not ReplicatedStorage:FindFirstChild("FilmYard") then
			return
		end
		scene.root:Destroy()
		scene.more:Destroy()
	end
	local root, more = Instance.new("Folder"), Instance.new("Folder")
	root.Name, more.Name = "Set", "MoreScrap"
	local own: Scene = { root = root, more = more, lamps = {}, hit = CFrame.identity, ribs = {}, isWhole = true }
	scene = own
	table.insert(jobs, function()
		buildWall(own)
	end)
	table.insert(jobs, function()
		buildDome(own)
	end)
	table.insert(jobs, function()
		planHeaps(own)
	end)
	for index = 1, #LOST do
		table.insert(jobs, function()
			addLost(own, index)
		end)
	end
	for _, crane in CRANES do
		table.insert(jobs, function()
			addCrane(own, crane.name, crane.x, crane.z, crane.turn)
		end)
	end
end

-- ---------- preparing

local function preload(assets: { string | Instance })
	task.spawn(function()
		-- A picture that can't load only looks missing.
		pcall(function()
			ContentProvider:PreloadAsync(assets)
		end)
	end)
end

local function work()
	while #jobs > 0 do
		local started = os.clock()
		repeat
			runJob()
		until #jobs == 0 or os.clock() - started > SLICE
		task.wait()
	end
end

local isPreparing = false
-- Call early. It returns at once and does the slow work a little on each frame. Safe to call twice.
function FilmStage.prepare()
	if isPreparing then
		return
	end
	isPreparing = true
	local p = FilmPictures
	local pictures: { string | Instance } = {
		p.burn,
		p.shield,
		p.gap,
		p.broken,
		p.dust,
		p.cone,
		p.glow,
		p.flare,
		p.streak,
		p.ring,
		p.rays,
		p.blast1,
		p.blast2,
		p.heat,
		p.puff,
		p.dusts,
		p.clouds[1],
		p.clouds[2],
		p.clouds[3],
	}
	for _, picture in p.Action do
		table.insert(pictures, picture)
	end
	for _, sky in { p.High, p.Night, p.Dawn } do
		for _, side in { sky.Bk, sky.Dn, sky.Ft, sky.Lf, sky.Rt, sky.Up } do
			table.insert(pictures, side)
		end
	end
	preload(pictures)
	planGround()
	task.spawn(function()
		work()
		local yard = ReplicatedStorage:WaitForChild("FilmYard", 30)
		if yard then
			local meshes: { string | Instance } = {}
			for _, piece in yard:GetDescendants() do
				table.insert(meshes, piece)
			end
			preload(meshes)
		end
		planScene()
		work()
		isPreparing = false
	end)
end

-- ---------- light

-- Sets a property for the film. If the server writes it meanwhile, the film keeps its own value and gives the newer one back
-- at the end. Returns how to change the film's value, and how to give the property back.
local function hold<T>(changed: RBXScriptSignal, read: () -> T, write: (T) -> (), value: T): ((T) -> (), () -> ())
	local newest = read()
	local ours, written = value, value
	local function apply()
		write(ours)
		written = read()
	end
	apply()
	local link = changed:Connect(function()
		if read() ~= written then
			newest = read()
			apply()
		end
	end)
	local function change(to: T)
		ours = to
		apply()
	end
	local function release()
		link:Disconnect()
		if read() == written then
			write(newest)
		end
	end
	return change, release
end

local function makeSky(pictures: FilmPictures.Sky): Sky
	local sky = Instance.new("Sky")
	sky.Name = "FilmSky"
	sky.SkyboxBk, sky.SkyboxDn, sky.SkyboxFt = pictures.Bk, pictures.Dn, pictures.Ft
	sky.SkyboxLf, sky.SkyboxRt, sky.SkyboxUp = pictures.Lf, pictures.Rt, pictures.Up
	sky.StarCount, sky.CelestialBodiesShown = 0, false
	local _, yaw = middle():ToOrientation()
	sky.SkyboxOrientation = V(0, math.deg(yaw), 0)
	return sky
end

-- Puts the film's light on. `undo` gets what takes it back.
export type SkyName = "High" | "Night" | "Dawn"
local function light(undo: { () -> () }): ((name: SkyName) -> (), (stops: number, moon: number) -> (), (
	clock: number,
	latitude: number
) -> ())
	local function signal(property: string): RBXScriptSignal
		return Lighting:GetPropertyChangedSignal(property)
	end
	local function color(property: string, read: () -> Color3, write: (Color3) -> (), value: Color3): (Color3) -> ()
		local change, release = hold(signal(property), read, write, value)
		table.insert(undo, release)
		return change
	end
	local function number(property: string, read: () -> number, write: (number) -> (), value: number): (number) -> ()
		local change, release = hold(signal(property), read, write, value)
		table.insert(undo, release)
		return change
	end
	local clockTime = number("ClockTime", function()
		return Lighting.ClockTime
	end, function(value)
		Lighting.ClockTime = value
	end, CLOCK)
	local latitude = number("GeographicLatitude", function()
		return Lighting.GeographicLatitude
	end, function(value)
		Lighting.GeographicLatitude = value
	end, 0)
	local ambient = color("Ambient", function()
		return Lighting.Ambient
	end, function(value)
		Lighting.Ambient = value
	end, AMBIENT)
	local outdoor = color("OutdoorAmbient", function()
		return Lighting.OutdoorAmbient
	end, function(value)
		Lighting.OutdoorAmbient = value
	end, OUTDOOR)
	local shift = color("ColorShift_Top", function()
		return Lighting.ColorShift_Top
	end, function(value)
		Lighting.ColorShift_Top = value
	end, SHIFT)
	local moonlight = number("Brightness", function()
		return Lighting.Brightness
	end, function(value)
		Lighting.Brightness = value
	end, MOON)
	local exposure = number("ExposureCompensation", function()
		return Lighting.ExposureCompensation
	end, function(value)
		Lighting.ExposureCompensation = value
	end, 0)
	-- The place's fog comes back once its air is parked, and lies over the moon like a veil.
	number("FogEnd", function()
		return Lighting.FogEnd
	end, function(value)
		Lighting.FogEnd = value
	end, 1e7)
	number("EnvironmentSpecularScale", function()
		return Lighting.EnvironmentSpecularScale
	end, function(value)
		Lighting.EnvironmentSpecularScale = value
	end, 1)
	number("EnvironmentDiffuseScale", function()
		return Lighting.EnvironmentDiffuseScale
	end, function(value)
		Lighting.EnvironmentDiffuseScale = value
	end, 0.5)

	local clouds = workspace.Terrain:FindFirstChildOfClass("Clouds")
	if clouds then
		local _, release = hold(clouds:GetPropertyChangedSignal("Enabled"), function()
			return clouds.Enabled
		end, function(value)
			clouds.Enabled = value
		end, false)
		table.insert(undo, release)
	end

	-- The place's own sky, air and effects wait outside Lighting. They are never destroyed, because they are the server's.
	local parked: { Instance } = {}
	local function park(item: Instance)
		-- A newer one replaces the one of the same name, which the server has destroyed.
		for index = #parked, 1, -1 do
			if parked[index].Name == item.Name and table.find(ARENA_SKY, item.Name) then
				table.remove(parked, index)
			end
		end
		table.insert(parked, item)
		item.Parent = nil
	end
	for _, item in Lighting:GetChildren() do
		if item:IsA("Sky") or item:IsA("Atmosphere") or item:IsA("PostEffect") then
			park(item)
		end
	end
	local arrivals = Lighting.ChildAdded:Connect(function(item)
		if table.find(ARENA_SKY, item.Name) then
			-- Not while it is still being added.
			task.defer(function()
				if item.Parent == Lighting then
					park(item)
				end
			end)
		end
	end)
	table.insert(undo, function()
		arrivals:Disconnect()
		for _, item in parked do
			-- Not if the server has put a newer one there.
			if not (table.find(ARENA_SKY, item.Name) and Lighting:FindFirstChild(item.Name)) then
				-- The server may have destroyed it meanwhile.
				pcall(function()
					item.Parent = Lighting
				end)
			end
		end
	end)

	local high, night = makeSky(FilmPictures.High), makeSky(FilmPictures.Night)
	local dawn = makeSky(FilmPictures.Dawn)
	local air = Instance.new("Atmosphere")
	air.Name = "FilmAir"
	air.Density, air.Offset, air.Glare, air.Haze = 0.17, 0, 0, 0
	air.Color, air.Decay = hex("1C2A52"), hex("2A2036")
	local bloom = Instance.new("BloomEffect")
	bloom.Name = "FilmBloom"
	local grade = Instance.new("ColorCorrectionEffect")
	grade.Name = "FilmGrade"
	bloom.Parent, grade.Parent = Lighting, Lighting
	table.insert(undo, function()
		local made: { Instance } = { high, night, dawn, air, bloom, grade }
		for _, item in made do
			item:Destroy()
		end
	end)

	local base, shines = 0, MOON
	local function sky(name: SkyName)
		local isHigh = name == "High"
		high.Parent = if isHigh then Lighting else nil
		night.Parent = if name == "Night" then Lighting else nil
		dawn.Parent = if name == "Dawn" then Lighting else nil
		air.Parent = if name == "Night" then Lighting else nil
		shines = MOON
		if name == "Dawn" then
			-- Violet in the shade and gold in the light, like the painted clouds.
			ambient(hex("5A4F96"))
			outdoor(hex("7C70BC"))
			shift(hex("6A4426"))
			base, shines = 0, 3.4
			exposure(base)
			bloom.Intensity, bloom.Size, bloom.Threshold = 0.5, 34, 1.3
			grade.TintColor, grade.Contrast, grade.Saturation = Color3.new(1, 1, 1), 0.14, 0.12
			return
		end
		-- High up the light is almost white, or a golden crate looks green.
		ambient(if isHigh then hex("2A2B36") else AMBIENT)
		outdoor(if isHigh then hex("3B3D4C") else OUTDOOR)
		shift(if isHigh then hex("4A4238") else SHIFT)
		base = if isHigh then -0.25 else 0
		exposure(base)
		bloom.Intensity = if isHigh then 0.4 else 0.55
		bloom.Size = if isHigh then 30 else 40
		bloom.Threshold = if isHigh then 1.35 else 1.18
		grade.TintColor = if isHigh then hex("E4EAFF") else hex("E8EEFF")
		grade.Contrast = if isHigh then 0.24 else 0.2
		grade.Saturation = if isHigh then 0.14 else 0.1
	end
	local function tune(stops: number, moon: number)
		exposure(base + stops)
		moonlight(shines * moon)
	end
	return sky, tune, function(clock: number, tilt: number)
		clockTime(clock)
		latitude(tilt)
	end
end
FilmStage.light = light
FilmStage.middle = middle

-- ---------- the stage

-- Finishes what isn't ready, without yielding. The sky starts as Night.
function FilmStage.new(isLight: boolean): Stage
	if standing then
		standing.destroy()
	end
	planGround()
	planScene()
	while #jobs > 0 do
		runJob()
	end
	local own = assert(scene, "The stage was not built")

	local folder = Instance.new("Folder")
	folder.Name = "FilmStage"
	local undo: { () -> () } = {}
	local isGone = false
	local function destroy()
		if isGone then
			return
		end
		isGone = true
		standing = nil
		-- The set waits for the next film.
		own.root.Parent = nil
		clearGround()
		for index = #undo, 1, -1 do
			undo[index]()
		end
		folder:Destroy()
		-- Last, so the hangar's light only goes on once everything is back.
		Lighting:SetAttribute("FilmStage", nil)
	end

	local stage: Stage = {
		frame = middle(),
		hit = own.hit,
		folder = folder,
		at = at,
		stand = stand,
		sky = function() end,
		tune = function() end,
		ribs = function(isShown: boolean)
			for _, rib in own.ribs do
				rib.Transparency = if isShown then RIBS else 1
			end
		end,
		crater = function()
			if not isGone then
				openCrater()
			end
		end,
		destroy = destroy,
	}
	standing = stage
	local worked, problem = pcall(function()
		Lighting:SetAttribute("FilmStage", true)
		local sky, tune = light(undo)
		stage.sky = function(name: SkyName)
			if not isGone then
				sky(name)
			end
		end
		stage.tune = function(stops: number, moon: number)
			if not isGone then
				tune(stops, moon)
			end
		end
		sky("Night")
		folder.Parent = workspace
		pasteGround()
		own.more.Parent = if isLight then nil else own.root
		own.root.Parent = folder
		for _, lamp in own.lamps do
			lamp:Emit(1)
		end
	end)
	if not worked then
		destroy()
		error(problem, 0)
	end
	return stage
end

return FilmStage
