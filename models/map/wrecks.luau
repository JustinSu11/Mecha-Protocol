-- Builds the wrecks of the arena in Studio from what wrecks.py wrote. Run it from a script that has the meshes and the
-- looks: made in memory for a test, or from their asset IDs.
--
--   local wrecks = require(folder.wrecks)(list, meshes, looks, far)
--   wrecks.kit()           puts the modules into ServerStorage.ScrapyardKit.Modules, where ArenaRotation takes them from,
--                          and the wall for the lifts into ScrapyardKit.BlastWall
--   wrecks.small()         puts the small things (houses, buses, cranes) into ReplicatedStorage.SmallThings. Each player's
--                          device stands them up around the wrecks (src/client/SmallThings.luau)
--   wrecks.trails(yard)    puts what lies on the way to each site into ScrapyardKit.Trails, once for each wreck that can stand
--                          there. ArenaRotation takes those of the wreck that it picked
--   wrecks.landmarks(yard) puts the landmark, the scrap walls, the rocks, the trees and the stadium wall into the yard's
--                          Arena.Landmarks, around the arena's attribute Middle, or else the middle of the yard
--
-- list: wrecks.json, and in `fixed` the place of each landmark. A map with a landmark, trees and ground of its own adds them
-- to `models` and `colors` (arenas/pieces.py). meshes: a MeshPart for each mesh, by name. looks: a SurfaceAppearance for each
-- paint. far: the meshes of the far backdrop, which only exist as uploaded assets, so a test with
-- meshes made in memory leaves it out.
local HttpService = game:GetService("HttpService")
local MaterialService = game:GetService("MaterialService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

-- The rock of the ground (arena_ground.luau). The terrain's texture override colors parts of this material, too.
local ROCK = Color3.fromRGB(131, 86, 66)
-- The parts of a rock that face up are paler, as on the cliffs.
-- As red as the rock: a yellower one turned olive in the shade.
local TOP = Color3.fromRGB(154, 104, 76)
-- The two layers that show in the cliffs of the ground, compared to its rock: a soft orange one that the wind wore back, and the
-- darker rock at the foot (`strata` in rocks.py). Each has the material that the ground shows there.
local LAYERS: { [string]: { material: Enum.Material, bright: Vector3 }? } = {
	band = { material = Enum.Material.Limestone, bright = Vector3.new(1.31, 1.29, 1.12) },
	low = { material = Enum.Material.Slate, bright = Vector3.new(0.91, 0.9, 0.91) },
}
-- Roblox draws the shadow of a cliff only near the camera. Further away the sun shone on the edges of the rocks in it, as thin white
-- lines on a dark wall. This is how much of their color the tops of those rocks keep. With 0.45 they were black next to the camera,
-- where the real shadow lies on them too.
local SHADED = 0.72
-- Roblox tints a mesh with the rock's picture paler and pinker than the terrain with the same color. This is what makes a rock's
-- red look like the ground's, measured in pictures of the game.
local MESH_RED = Vector3.new(0.98, 0.9, 0.81)
-- What the color of old concrete is mixed from, with the ground of the map (a tint: it darkens the picture of the slabs).
local SLAB = Color3.fromRGB(128, 128, 128)
-- The same for the broken slabs around a lift: the gray of its curb.
local APRON = Color3.fromRGB(71, 79, 86)
-- Where a quarry cut into the rock, it's fresh and pale (STONE in draw.py).
local STONE = Color3.fromRGB(178, 164, 138)
-- The walls of a cut step, one row in them and the lowest one. They are darker than its top, or nobody sees where a step ends.
local STONES: { [string]: number } = { stone = 0.86, stone_top = 0.92, stone_low = 0.72 }
-- Pieces of cliff wall show the rock's picture as large as the ground around them does (STUDS in arena_ground.luau). On a rock that a
-- mech walks past it looked blurred, so there and on cut stone one picture covers this share of it.
local NEAR = 0.4
-- The sand of the ground, for what the wind blew over streets.
local SAND = Color3.fromRGB(134, 108, 75)
-- The dust of the ground, for the rims of footprints.
local DUST = Color3.fromRGB(132, 88, 55)
-- What the ground of a footprint gets darker by: the damp earth under the dust.
local HOLE = Color3.fromRGB(38, 32, 28)
-- The same in packed snow: a blue shade, or a print is a brown spot.
local PACKED_HOLE = Color3.fromRGB(72, 96, 136)
-- What oil and fire left on the ground.
local OIL = Color3.fromRGB(84, 44, 14)
-- The folded sheet metal behind the cars of a heap, a dull dark brown without a picture (tried in Studio on 2026-12-26). Darker or
-- shiny, it looks like black holes in the shade, and lighter like plaster between the cars.
local HOLLOW = Color3.fromRGB(50, 39, 30)
-- How much sand each strip around a place has in its color, from the place outward (BORDER in wrecks.py).
local BORDER: { [string]: number? } =
	{ edge1 = 0.14, edge2 = 0.28, edge3 = 0.42, edge4 = 0.56, edge5 = 0.7, edge6 = 0.84 }
-- What most people in a sector of the stands wear. The tint of a segment says which sector it's in (stadium.py), and the lights
-- there have the same hue (SECTORS in draw.py).
local SECTIONS = { "#5D80B8", "#C47D46", "#53A074", "#C0607E", "#D0A02E", "#8E6CA9", "#529EA3", "#B0564A" }
-- How many pictures the big screens have (StadiumScreen1 and on). No two screens next to each other show the same.
local SCREENS = 4
-- How high the light over a place goes. Its bright middle stands in a dark edge, or a pale one is lost in front of the sky
-- (critique-3.md, 5, and critique-4.md, 2). For each: how wide it is, how much of its color is black, how see-through it is, and
-- how much it shines.
-- Up close a beam would be a wall of glass, so src/client/SiteBeams.luau makes each as wide as it is far away.
local BEAM_HEIGHT = 4000
-- Some beams are cut into pieces, because their color is close to that of another place: this many studs of light, and this many
-- without. Larger gaps looked like a fault.
local LIT, UNLIT = 320, 60
-- It fades in over this many studs from the top of its mast, or it ends there like a rod that was cut off.
local FADE_IN = 100
-- A wide edge in the place's color, dark enough to stand out from the sky (0.77 bright), and a core that is almost white. Pale
-- lines of equal color vanished in the sky (2026-12-26). The numbers are each layer's width and its transparency.
local BEAM_LAYERS = { { 72, 0.05 }, { 32, 0 } }
local EDGE, CORE = 0.45, 0.95
-- The ring on the ground at the foot of a light: how far from its middle, how wide its line is, and how far under the top of the
-- mast the ground lies (27 meters).
local RING, RING_LINE, MAST = 82, 12, 77
-- How bright the numbers of the gates glow. At full strength Roblox blurred them into blots.
local NUMBER_GLOW = 0.4
-- The same for the lines of light along the decks and the lamps of the stands. At full strength they were louder than the crowd
-- and than what stands in front of them.
local STAND_GLOW = 0.5
local STANDS: { [string]: boolean? } = { StadiumStand = true, StadiumScreen = true, StadiumTower = true }
local PLATE = Color3.fromRGB(20, 20, 22)
-- Mesas in the haze stand around the stadium, or a flat blue line lies behind it. They are the rocks of the arena, as large as
-- Roblox lets a mesh get. How many there are, how far from the middle, how much of their color is haze, and how many degrees to
-- both sides of the hangar stay free.
local MESAS, MESA_NEAR, MESA_FAR, HAZE, FREE = 30, 11000, 13500, 0.2, 35
-- No stacks: their necks are thin, and from the air such a cap seemed to float over the stands.
local MESA_ROCKS = { "Butte", "Wall", "Butte" }
local HAZE_COLOR = Color3.fromRGB(168, 186, 200)
local LARGEST = 2048
-- How far from the middle small plants and stones lie on a map that doesn't say how large it is.
local COVERED = 7800
-- How far under the ground of the arena the mesas start. Around them lies a plain, this wide and this deep. The hollows of the arena
-- are up to 452 studs deep, and a plain at 450 covered one like snow.
local MESA_LOW, PLAIN, PLAIN_LOW = 225, 60000, 700
-- How far the foot of a mesa reaches into it, and how much wider than the mesa it is.
local FOOT_IN, FOOT_WIDE = 90, 1.25
-- Between the mesas and in front of them lie low ridges: how many, how near and far, and how high at most next to the mesas. With 30
-- towers alone on a pale plate that ended in a knife edge, seven critics on 2026-12-26 called it unfinished.
local RIDGES, RIDGE_NEAR, RIDGE_FAR, RIDGE_HIGH = 46, 11000, 16500, 0.34
-- How high the earth lies around the foot of a mesa on maps 2 to 8, and how far to both sides of it.
local SLOPE_HIGH, SLOPE_ASIDE = 260, 700
-- How deep the foot of a tree is in the ground.
local FOOT = 5
-- Boulders below this scale end at half the height of a normal mech. They load and leave with the player, like fallen blocks.
local SMALL_BOULDER = 0.25

-- A mesh without paint can have a material and a color, or one color for each tint that its place can ask for.
export type Mesh = {
	name: string,
	paint: string?,
	material: string?,
	color: string?,
	colors: { string }?,
	middle: { number },
}
export type Solid = { shape: string, size: { number }, at: { number } }
-- One of the pieces that wrecks share: where it stands, how much it's stretched, and the color of its paint.
export type Shared = { piece: string, at: { number }, scale: { number }?, paint: string? }
export type Item = {
	name: string,
	group: string,
	material: string,
	meshes: { Mesh },
	solid: { Solid },
	scrap: { { number } },
	small: { Shared }?,
	-- The light over the mast of a place.
	beam: { at: { number }, color: string, dashed: boolean? }?,
	-- A thin tower that a mech knocks over.
	falls: boolean?,
	-- The ground around a wreck, for its meshes with the paint "stain".
	ground: { material: string, color: string }?,
	rocks: { Shared }?,
}
export type Place = {
	piece: string,
	at: { number },
	scale: { number }?,
	tint: number?,
	-- True for a rock that is set into a cliff: it stands exactly there.
	set: boolean?,
	-- How many studs lower than usual a boulder stands, or it hangs on one side (boulder_sinks.py).
	sink: number?,
	-- True where the cliff goes on over such a rock: a pale top in the middle of a wall looks like a shelf.
	bald: boolean?,
	-- True where the cliff stands between such a rock and the sun (arenas/pieces.py).
	shaded: boolean?,
	-- The ground that a footprint lies on.
	ground: { material: string, color: string }?,
}
export type List = {
	models: { Item },
	fixed: { Place },
	-- The ways to the places (KITS and put_trails in arena_places.py): the spots of each site, and for each wreck the groups of its
	-- own things that lie on them.
	trails: {
		spots: { { site: number, group: string, at: { number } } },
		kits: { [string]: { [string]: { Shared } } },
	}?,
	-- Blocks that close the low gaps under them, where a small mech would get stuck (low_gaps.py).
	fillers: { { size: { number }, at: { number } } }?,
	-- `top` is for the ledges of the rocks, if they aren't just paler rock, such as snow.
	colors: {
		rock: string,
		band: string,
		low: string,
		top: string,
		dust: string,
		stone: string,
		ground: string,
		packed: string?,
	}?,
}

local function vector(list: { number }): Vector3
	return Vector3.new(list[1], list[2], list[3])
end

local function brighter(color: Color3, by: Vector3): Color3
	return Color3.new(math.min(color.R * by.X, 1), math.min(color.G * by.Y, 1), math.min(color.B * by.Z, 1))
end

-- The name of a material of the ground with the same pictures, but finer. Without the ground's own, a part keeps the plain material.
local function fine(material: Enum.Material): string
	local name = `ArenaNear{material.Name}`
	local ground = MaterialService:FindFirstChild(`YardTerrain{material.Name}`)
	if ground and ground:IsA("MaterialVariant") then
		local old = MaterialService:FindFirstChild(name)
		local near = if old and old:IsA("MaterialVariant") then old else ground:Clone()
		near.Name = name
		near.StudsPerTile = ground.StudsPerTile * NEAR
		near.Parent = MaterialService
	end
	return name
end

local function hidden(part: BasePart)
	part.Anchored = true
	part.Transparency = 1
	part.CastShadow = false
	part.CanTouch = false
end

return function(
	list: List,
	meshes: { [string]: MeshPart },
	looks: { [string]: SurfaceAppearance },
	far: { [string]: SpecialMesh }?
)
	local items: { [string]: Item } = {}
	for _, item in list.models do
		items[item.name] = item
	end
	local rockColor = if list.colors then Color3.fromHex(list.colors.rock) else ROCK
	-- The sun makes a top lighter by itself. With more than this, white lines ran around each step of a gray rock.
	local meshRed = if list.colors then Vector3.one else MESH_RED
	local topColor = if list.colors then Color3.fromHex(list.colors.top) else TOP
	local dustColor = if list.colors then Color3.fromHex(list.colors.dust) else DUST
	-- Toward the red of the cliffs around it, or the quarry looks like something that was built there.
	local stoneColor = (if list.colors then Color3.fromHex(list.colors.stone) else STONE):Lerp(rockColor, 0.18)

	-- What a weak phone sees of a piece from far away (arena_far.py). It lies inside of the real one, and its mesh is as large
	-- as the arena, so it's drawn on every device.
	local function backdrop(name: string, at: CFrame): Part?
		local mesh = far and far[`Far{name}`]
		if not mesh then
			return nil
		end
		local part = Instance.new("Part")
		part.Name = `Far{name}`
		part.Size = Vector3.one
		part.CFrame = at
		part.Anchored = true
		part.CastShadow = false
		part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
		-- SmoothPlastic would shine white where the sun hits it.
		part.Material = Enum.Material.Plastic
		mesh:Clone().Parent = part
		return part
	end

	-- The color of a flat sheet or a clod on the ground of a place (stain in wrecks.py), nil for everything else.
	local function groundColor(item: Item, paint: string?): Color3?
		if not item.ground then
			return nil
		end
		local own = Color3.fromHex(item.ground.color)
		local hole = HOLE
		-- On snow, earth colors looked like tan stickers. What is pressed into it is blue-gray, and its edges fade into the snow.
		local packed = list.colors and list.colors.packed
		if packed and not item.name:find("^LiftFrame") then
			own, hole = Color3.fromHex(packed), PACKED_HOLE
		elseif list.colors then
			-- What the wind blew over it, or the floor of a place looks like a sticker on snow or on pink sand.
			-- The sand around a lift is all dust: with some of the first arena's tan in it, each lift had a pale rim on moss and ash.
			own = own:Lerp(dustColor, if item.name:find("^LiftFrame") then 1 else 0.4)
		end
		if paint == "stain" then
			return own
		elseif BORDER[paint] then
			return own:Lerp(if list.colors then dustColor else SAND, BORDER[paint])
		elseif paint == "print" then
			return own:Lerp(hole, 0.4)
		elseif paint == "worn" then
			return own:Lerp(hole, 0.15)
		elseif paint == "deep" then
			return own:Lerp(hole, 0.5)
		elseif paint == "oil" then
			-- Warm brown and faint, or a spot on the sand looks like a sticker.
			return own:Lerp(OIL, 0.18)
		elseif paint == "soak" then
			return own:Lerp(OIL, 0.4)
		elseif paint == "clod" then
			-- Earth that was turned over is a little lighter. Its slopes catch more sun than the ground as it is.
			return own:Lerp(Color3.new(1, 1, 1), 0.04)
		end
		return nil
	end

	-- One mesh of a piece, around the piece's own middle.
	local function shown(item: Item, mesh: Mesh, tint: number?): MeshPart
		local part = meshes[mesh.name]:Clone()
		part.Name = mesh.name
		part.Position = vector(mesh.middle)
		part.Anchored = true
		part.CanTouch = false
		-- A rock is its own solid shape. Its pale top is a second mesh that lies on it, and a bald one is as red as the rest.
		local isShaded = mesh.paint == "shaded"
		local isRock, isBald = item.group == "rock", mesh.paint == "bald" or isShaded
		local isTop = isBald or mesh.paint == "top"
		local onGround = groundColor(item, mesh.paint)
		part.CanCollide, part.CanQuery = isRock and not isTop, isRock and not isTop
		part.Material = Enum.Material.Metal
		part.Color = Color3.new(1, 1, 1)
		if isRock then
			local layer = LAYERS[mesh.paint or ""]
			part.Material = if isTop and not isBald
				then Enum.Material.Basalt
				elseif layer then layer.material
				else Enum.Material.Rock
			local bright = if layer then layer.bright else Vector3.one
			-- The other maps have a color of their own for each layer.
			part.Color = if isTop and not isBald
				then topColor
				elseif list.colors and layer then Color3.fromHex(list.colors[mesh.paint])
				elseif mesh.paint == "band" then brighter(rockColor, bright)
				else brighter(brighter(rockColor, meshRed), if isShaded then Vector3.one * SHADED else bright)
			if string.find(item.name, "Face") ~= 1 then
				part.MaterialVariant = fine(part.Material)
			end
		elseif item.group == "rubble" then
			part.Material, part.Color = Enum.Material.Rock, brighter(rockColor, meshRed):Lerp(topColor, 0.15)
			part.MaterialVariant = fine(part.Material)
		elseif item.group == "track" then
			part.Material, part.Color = Enum.Material.Ground, dustColor
		elseif STONES[mesh.paint or ""] then
			local bright = STONES[mesh.paint or ""]
			-- Without ArenaStone, whose lines of the saw looked like the mortar of a wall.
			part.Material = Enum.Material.Limestone
			part.MaterialVariant = fine(part.Material)
			part.Color = Color3.new(
				math.min(stoneColor.R * bright, 1),
				math.min(stoneColor.G * bright, 1),
				math.min(stoneColor.B * bright, 1)
			)
		elseif onGround and item.ground then
			part.Material, part.Color = (Enum.Material :: any)[item.ground.material], onGround
			if list.colors and list.colors.packed and not item.name:find("^LiftFrame") then
				part.Material = Enum.Material.Snow
			end
			part.CastShadow = mesh.paint == "clod"
		elseif mesh.paint == "sand" then
			part.Material, part.Color = Enum.Material.Sand, if list.colors then dustColor else SAND
		elseif mesh.paint == "lamp" then
			-- The eye of the giant that still burns.
			part.Material, part.Color = Enum.Material.Neon, Color3.fromRGB(214, 128, 44)
		elseif mesh.colors then
			part.Material = if mesh.material then (Enum.Material :: any)[mesh.material] else Enum.Material.Plastic
			part.Color = Color3.fromHex(mesh.colors[tint or 1])
			if string.find(item.name, "StadiumNumber") == 1 then
				part.Color = Color3.new():Lerp(part.Color, NUMBER_GLOW)
			end
		elseif mesh.material and mesh.color then
			part.Material, part.Color = (Enum.Material :: any)[mesh.material], Color3.fromHex(mesh.color)
		end
		if mesh.paint == "auto_core" then
			part.Material, part.Color = Enum.Material.Concrete, HOLLOW
		elseif mesh.paint and string.find(mesh.paint, "^auto_") then
			-- The sheet metal behind the cars casts the shadow of the whole heap. When every car shaded the next one, the heaps were
			-- nearly black (DESIGN.md, "How bright is bright").
			part.CastShadow = false
		end
		if STANDS[item.name] and (mesh.paint == "tier" or mesh.paint == "light") then
			part.Color = Color3.new():Lerp(part.Color, STAND_GLOW)
		end
		-- The plate behind a gate's number is near black, without the picture of the other dark paint.
		local isPlate = mesh.paint == "dark" and string.find(item.name, "StadiumNumber") == 1
		if isPlate then
			part.Material, part.Color = Enum.Material.SmoothPlastic, PLATE
		end
		local look = not isPlate
			and mesh.paint
			and mesh.paint ~= "auto_core"
			and looks[if mesh.paint == "screen" then `screen{((tint or 1) - 1) % SCREENS + 1}` else mesh.paint]
		-- Without a picture and without a color a mesh stands there in plain white, as all plants once did. "any" gets its color later.
		local isBare = not look and mesh.paint ~= "any" and part.Color == Color3.new(1, 1, 1)
		assert(not isBare, `{mesh.name} has neither a paint nor a color in the list`)
		if look then
			local own = look:Clone()
			if mesh.paint == "crowd" or mesh.paint == "fans" then
				-- The blocks of the guests wear the color of the section across the arena.
				local section = (tint or 1) + if mesh.paint == "fans" then #SECTIONS / 2 else 0
				own.Color = Color3.fromHex(SECTIONS[(section - 1) % #SECTIONS + 1])
			end
			if mesh.paint == "paving" and list.colors then
				-- The bright slabs around a lift looked like bathroom tiles: they are old concrete under the map's dust.
				own.Color = dustColor:Lerp(SLAB, 0.3)
			end
			if mesh.paint == "apron" and list.colors then
				-- In the first arena's brown these slabs lay on snow and moss like sheets of cardboard.
				own.Color = dustColor:Lerp(APRON, 0.6)
			end
			if list.colors and not (item.name:find("^Stadium") or item.name:find("^LiftFrame")) then
				-- What has lain there for years is dirty with the map's own dust. Clean and pale, the dead mechs, the houses and the
				-- cars looked like toys on every map, and a plate of a wall on a dark cliff like a missing picture.
				local isOld = item.name:find("^LostMech") or item.name:find("^Giant") or item.name:find("^PlateWall")
				own.Color = own.Color:Lerp(dustColor, if isOld then 0.35 else 0.22)
			end
			own.Parent = part
		end
		return part
	end

	-- The light that goes up from the mast of a place, in the place's color. Players see it over every hill, and it fades out
	-- toward the sky.
	local function beam(at: Vector3, color: Color3, dashed: boolean?): Part
		local foot = Instance.new("Part")
		foot.Name = "Beam"
		foot.Size = Vector3.one
		hidden(foot)
		foot.CanCollide, foot.CanQuery = false, false
		foot.Position = at
		foot:AddTag("SiteBeam")
		local long = if dashed then LIT else BEAM_HEIGHT / 2
		for from = 0, BEAM_HEIGHT - long, if dashed then LIT + UNLIT else long do
			local low, high = Instance.new("Attachment"), Instance.new("Attachment")
			low.Position, high.Position = Vector3.yAxis * from, Vector3.yAxis * (from + long)
			low.Parent, high.Parent = foot, foot
			for order, layer in BEAM_LAYERS do
				local width, clear = table.unpack(layer)
				local brightness = 0.2126 * color.R + 0.7152 * color.G + 0.0722 * color.B
				local function see(height: number): number
					return clear + (1 - clear) * math.clamp(height / BEAM_HEIGHT * 2 - 1, 0, 1)
				end
				local light = Instance.new("Beam")
				light.Attachment0, light.Attachment1 = low, high
				light.Width0, light.Width1 = width, width
				light.Color = ColorSequence.new(
					if order == 1
						then Color3.new():Lerp(color, math.min(1, EDGE / brightness))
						else color:Lerp(Color3.new(1, 1, 1), CORE)
				)
				local start = if from == 0 then 1 else see(from)
				light.Transparency = NumberSequence.new({
					NumberSequenceKeypoint.new(0, start),
					NumberSequenceKeypoint.new(FADE_IN / long, see(from)),
					NumberSequenceKeypoint.new(1, see(from + long)),
				})
				light.LightEmission, light.LightInfluence = 0, 0
				light.ZOffset = order -- the middle in front of the edge
				light.FaceCamera = true
				light.Parent = foot
			end
		end
		-- The ring: two half circles between the same two points, bowed to either side.
		local west, east = Instance.new("Attachment"), Instance.new("Attachment")
		west.CFrame = CFrame.fromMatrix(Vector3.new(-RING, -MAST, 0), Vector3.zAxis, Vector3.yAxis)
		east.CFrame = CFrame.fromMatrix(Vector3.new(RING, -MAST, 0), -Vector3.zAxis, Vector3.yAxis)
		west.Parent, east.Parent = foot, foot
		for _, side in { 1, -1 } do
			local half = Instance.new("Beam")
			half.Name = "Ring"
			half.Attachment0, half.Attachment1 = west, east
			half.CurveSize0, half.CurveSize1 = side * RING * 4 / 3, side * RING * 4 / 3
			half.Segments = 24
			half.Width0, half.Width1 = RING_LINE, RING_LINE
			half.Color = ColorSequence.new(color)
			half.Transparency = NumberSequence.new(0)
			half.LightEmission, half.LightInfluence = 0.3, 0
			half.FaceCamera = true
			half.Enabled = false
			half.Parent = foot
		end
		return foot
	end

	-- One wreck around the middle of the ground under it: the meshes that players see, the solid shapes that mechs and
	-- shots touch, and the marks where Scrap can come up.
	local function build(item: Item, tint: number?): Model
		local model = Instance.new("Model")
		model.Name = item.name
		-- Every player's device keeps all of them, or the far ones would be missing on the horizon. What is too low to be seen
		-- from afar comes and goes with the player.
		local isBlock = string.find(item.name, "CliffBlock") == 1
		local low = item.group == "plant" or item.group == "mark" or item.group == "rubble" or isBlock
		model.ModelStreamingMode = if low then Enum.ModelStreamingMode.Default else Enum.ModelStreamingMode.Persistent
		local root = Instance.new("Part")
		root.Name = "Root"
		root.Size = Vector3.one
		hidden(root)
		root.CanCollide, root.CanQuery = false, false
		root.CFrame = CFrame.identity
		root.Parent = model
		model.PrimaryPart = root
		for _, mesh in item.meshes do
			shown(item, mesh, tint).Parent = model
		end
		for _, rock in item.rocks or {} do
			local kind = items[rock.piece]
			local scale = if rock.scale then vector(rock.scale) else Vector3.one
			for _, mesh in kind.meshes do
				local part = shown(kind, mesh)
				local clod = groundColor(item, "clod")
				if kind.group == "track" and item.ground and clod then
					part.Material, part.Color = (Enum.Material :: any)[item.ground.material], clod
					if list.colors and list.colors.packed then
						part.Material = Enum.Material.Snow
					end
				end
				part.Size *= scale
				part.CFrame = CFrame.new(table.unpack(rock.at)) * CFrame.new(vector(mesh.middle) * scale)
				part.Parent = model
			end
		end
		if item.small and #item.small > 0 then
			local small = Instance.new("StringValue")
			small.Name = "Small"
			small.Value = HttpService:JSONEncode(item.small)
			small:AddTag("SmallThings")
			small.Parent = model
		end
		if #item.solid > 0 then
			local solid = Instance.new("Model")
			solid.Name = "Solid"
			for _, shape in item.solid do
				local part = Instance.new("Part")
				hidden(part)
				part.Material = (Enum.Material :: any)[item.material]
				part.Size = vector(shape.size)
				part.CFrame = CFrame.new(table.unpack(shape.at))
				if shape.shape == "Cylinder" then
					-- A cylinder in Roblox lies along X.
					part.Shape = Enum.PartType.Cylinder
					part.Size = Vector3.new(shape.size[2], shape.size[1], shape.size[3])
					part.CFrame *= CFrame.Angles(0, 0, math.pi / 2)
				end
				part.Parent = solid
			end
			solid.Parent = model
		end
		if item.beam then
			beam(vector(item.beam.at), Color3.fromHex(item.beam.color), item.beam.dashed).Parent = model
		end
		local simple = backdrop(item.name, CFrame.identity)
		if simple then
			simple.Parent = model
		end
		if #item.scrap > 0 then
			local spots = Instance.new("Folder")
			spots.Name = "ScrapSpots"
			for _, at in item.scrap do
				local mark = Instance.new("Part")
				mark.Name = "ScrapSpot"
				mark.Size = Vector3.one
				hidden(mark)
				mark.CanCollide, mark.CanQuery = false, false
				mark.Position = vector(at)
				mark.Parent = spots
			end
			spots.Parent = model
		end
		return model
	end

	local ground = RaycastParams.new()
	ground.FilterType = Enum.RaycastFilterType.Include
	ground.FilterDescendantsInstances = { workspace.Terrain }

	-- Where a rock or a tree stands on the ground. The lowest third of a rock is in it, also where the ground is lowest under
	-- it, and `sink` studs more where that isn't enough (boulder_sinks.py). Of a tree only the foot counts.
	local function seated(at: CFrame, model: Model, isTree: boolean, sink: number): CFrame
		local size = if isTree then Vector3.zero else model:GetExtentsSize()
		local lowest = math.huge
		for step = 0, 8 do
			local side = if step == 0 then Vector3.zero else CFrame.Angles(0, step * math.pi / 4, 0).LookVector
			local over = at.Position + side * size * 0.35 + Vector3.yAxis * 500
			local hit = workspace:Raycast(over, Vector3.yAxis * -1000, ground)
			if hit then
				lowest = math.min(lowest, hit.Position.Y)
			end
		end
		assert(lowest < math.huge, `There is no ground under a {model.Name}`)
		-- A boulder is widest just over its middle. With two thirds of it over the ground, its round side hung over the grass
		-- (The Watch Hill, 2026-12-26). The first arena keeps the height that its pictures show.
		local over = if isTree
			then -FOOT
			elseif list.colors and string.match(model.Name, "^Boulder") then size.Y * -0.03
			else size.Y / 6
		return at.Rotation + Vector3.new(at.X, lowest + over - sink, at.Z)
	end

	-- Loose stones lie on the slope as it is, or those on its lower side hang in the air. Next to a step they stay level, on the
	-- lowest ground under them.
	local function laid(at: CFrame, model: Model): CFrame
		local size = model:GetExtentsSize() * 0.3
		local function under(side: Vector3): Vector3
			local start = at.Position + side + Vector3.yAxis * 500
			local hit = workspace:Raycast(start, Vector3.yAxis * -1000, ground)
			-- At the foot of a cliff that is higher than that, the ray starts in the rock: that side is a wall.
			return if hit then hit.Position else start
		end
		local right, left = under(at.RightVector * size.X), under(at.RightVector * -size.X)
		local ahead, behind = under(at.LookVector * size.Z), under(at.LookVector * -size.Z)
		local up = (right - left):Cross(ahead - behind).Unit
		local lowest = math.min(right.Y, left.Y, ahead.Y, behind.Y)
		assert(lowest < at.Y + 499, `There is no ground under a {model.Name}`)
		if up.Y < 0.85 then
			return at.Rotation + Vector3.new(at.X, lowest - 1, at.Z)
		end
		-- Over a hump it goes down to the lower one of the two lines.
		local hump = math.abs(right.Y + left.Y - ahead.Y - behind.Y) / 4
		local middle = (right + left + ahead + behind) / 4 - up - Vector3.yAxis * hump
		return CFrame.fromMatrix(middle, (right - left).Unit, up)
	end

	-- The places of the wrecks are level, but a wall or a giant's leg stands on open land. Each small thing beside it goes up or
	-- down to the ground, or it hangs in the air.
	local function settle(model: Model)
		local small = model:FindFirstChild("Small")
		if not (small and small:IsA("StringValue")) then
			return
		end
		local things = HttpService:JSONDecode(small.Value)
		for _, thing in things do
			local over = model:GetPivot() * Vector3.new(thing.at[1], 500, thing.at[3])
			local hit = workspace:Raycast(over, Vector3.yAxis * -1000, ground)
				-- The Caldera's needle stands in a crater, and some of its steam vents lie on hills more than 500 studs above it.
				or workspace:Raycast(over + Vector3.yAxis * 2500, Vector3.yAxis * -4000, ground)
			assert(hit, `There is no ground under a {thing.piece} of the {model.Name}`)
			thing.at[2] += hit.Position.Y - model:GetPivot().Position.Y
		end
		small.Value = HttpService:JSONEncode(things)
	end

	-- The mesas around the stadium. `away` is where the hangar is.
	local function horizon(middle: Vector3, away: Vector3): Model
		local ring = Instance.new("Model")
		ring.Name = "Horizon"
		ring.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
		local pick = Random.new(7)
		local hangar = Vector3.new(away.X - middle.X, 0, away.Z - middle.Z)
		for index = 1, MESAS + RIDGES do
			local isRidge = index > MESAS
			local turned = CFrame.Angles(
				0,
				(index + pick:NextNumber(-0.35, 0.35)) / (if isRidge then RIDGES else MESAS) * 2 * math.pi,
				0
			)
			local kind = items[if isRidge then "Wall" else MESA_ROCKS[index % #MESA_ROCKS + 1]]
			local far, spin = pick:NextNumber(MESA_NEAR, MESA_FAR), pick:NextNumber(0, 2 * math.pi)
			local share = pick:NextNumber(0.72, 1)
			if isRidge then
				far, share = pick:NextNumber(RIDGE_NEAR, RIDGE_FAR), pick:NextNumber(0.5, 1)
			end
			if not kind or hangar.Magnitude > 1 and hangar:Angle(turned.LookVector) < math.rad(FREE) then
				continue
			end
			local turnedTo = CFrame.new(middle) * turned
			-- A low rock is stretched, or the stadium hides it.
			local function rock(
				from: Item,
				low: number,
				width: number,
				high: (number) -> number,
				own: Color3?,
				side: number?
			)
				local mesa = Instance.new("Model")
				local tall, wide = 0, 0
				for _, mesh in from.meshes do
					local part = shown(from, mesh)
					part.MaterialVariant = "" -- so far away, the fine picture only flickers
					part.CanCollide, part.CanQuery, part.CastShadow = false, false, false
					part.Color = (own or part.Color):Lerp(HAZE_COLOR, HAZE)
					tall = math.max(tall, part.Position.Y + part.Size.Y / 2)
					wide = math.max(wide, part.Size.X, part.Size.Y, part.Size.Z)
					part.Parent = mesa
				end
				local grow = Vector3.new(1, high(wide / tall), 1) * (width / wide)
				for _, part in mesa:GetChildren() :: { any } do
					part.Size = (part.Size * grow):Min(Vector3.one * LARGEST)
					part.Position *= grow
				end
				mesa.WorldPivot = CFrame.identity
				mesa:PivotTo(turnedTo * CFrame.new(side or 0, -low, -far) * CFrame.Angles(0, spin, 0))
				mesa.Parent = ring
				return mesa
			end
			local first = rock(kind, if isRidge then PLAIN_LOW else MESA_LOW, LARGEST * share, function(slim)
				return math.min(slim, 2.2) * (if isRidge then RIDGE_HIGH else 1)
			end)
			-- The mesas start high over the plain. From the air it showed, and all seven critics of 2026-12-27 saw rocks that float.
			-- So on maps 2 to 8 each stands on a broad foot of its own rock, and that in a slope of the plain's earth.
			local foot, earth = items.Butte, list.colors and list.colors.ground
			if not isRidge and foot and earth then
				spin += 2
				rock(foot, PLAIN_LOW, LARGEST, function(slim)
					return slim * (PLAIN_LOW - MESA_LOW + 90) / LARGEST
				end)
				for _, side in { -SLOPE_ASIDE, SLOPE_ASIDE } do
					spin += 2
					rock(foot, PLAIN_LOW, LARGEST, function(slim)
						return slim * SLOPE_HIGH / LARGEST
					end, Color3.fromHex(earth):Lerp(Color3.new(), 0.3), side)
				end
			elseif not isRidge then
				-- It starts high over the plain. From the air it hung there, so its lowest rock comes a second time as its foot.
				local lowest, pivot = first:GetChildren()[1] :: any, first:GetPivot()
				local base = lowest:Clone()
				local drop, high = PLAIN_LOW - MESA_LOW, PLAIN_LOW - MESA_LOW + FOOT_IN
				base.Size = Vector3.new(lowest.Size.X * FOOT_WIDE, high, lowest.Size.Z * FOOT_WIDE)
					:Min(Vector3.one * LARGEST)
				local at = pivot:ToObjectSpace(lowest.CFrame)
				base.CFrame = pivot * (at.Rotation + Vector3.new(at.X, high / 2 - drop, at.Z))
				base.Parent = first
			end
		end
		-- A part can't be that wide, but its mesh can. A cylinder lies along X.
		local plain = Instance.new("Part")
		plain.Name = "Plain"
		plain.Anchored = true
		plain.CanCollide, plain.CanQuery, plain.CanTouch, plain.CastShadow = false, false, false, false
		plain.Size = Vector3.new(4, LARGEST, LARGEST)
		plain.CFrame = CFrame.new(middle - Vector3.yAxis * PLAIN_LOW) * CFrame.Angles(0, 0, math.pi / 2)
		-- The sun shines on all of it at once, so it's far darker than the ground, or the arena stands on a white table.
		local ground = list.colors and list.colors.ground
		plain.Color = if ground
			then Color3.fromHex(ground):Lerp(Color3.new(), 0.45):Lerp(HAZE_COLOR, HAZE / 2)
			else (if list.colors then dustColor else SAND):Lerp(Color3.new(), 0.4):Lerp(HAZE_COLOR, HAZE)
		local wide = Instance.new("SpecialMesh")
		wide.MeshType = Enum.MeshType.Cylinder
		wide.Scale = Vector3.new(1, PLAIN / LARGEST, PLAIN / LARGEST)
		wide.Parent = plain
		plain.Parent = ring
		return ring
	end

	local Wrecks = {}

	function Wrecks.kit(): number
		local folder = ServerStorage.ScrapyardKit.Modules
		folder:ClearAllChildren()
		for _, item in list.models do
			if item.group == "module" then
				build(item).Parent = folder
				task.wait()
			elseif item.group == "wall" then
				local old = ServerStorage.ScrapyardKit:FindFirstChild(item.name)
				if old then
					old:Destroy()
				end
				build(item).Parent = ServerStorage.ScrapyardKit
			end
		end
		return #folder:GetChildren()
	end

	function Wrecks.small(): number
		local old = ReplicatedStorage:FindFirstChild("SmallThings")
		if old then
			old:Destroy()
		end
		local folder = Instance.new("Folder")
		folder.Name = "SmallThings"
		for _, item in list.models do
			if item.group == "small" then
				local model = Instance.new("Model")
				model.Name = item.name
				model:SetAttribute("Falls", item.falls)
				for _, mesh in item.meshes do
					local part = shown(item, mesh)
					-- The paint "any" takes the color that the thing was given where it stands.
					part:SetAttribute("Painted", mesh.paint == "any" or nil)
					part.Parent = model
				end
				model.Parent = folder
			end
		end
		-- The plants and loose stones that this map has. Each player's device stands up more of them around the camera
		-- (src/client/GroundCover.luau).
		local cover = ReplicatedStorage:FindFirstChild("GroundCover")
		if cover then
			cover:Destroy()
		end
		cover = Instance.new("Folder")
		cover.Name = "GroundCover"
		local isUsed: { [string]: boolean } = {}
		for _, place in list.fixed do
			isUsed[place.piece] = true
		end
		for _, item in list.models do
			-- The carpet of a meadow is only ever there.
			local isMeadow = string.match(item.name, "^Meadow") ~= nil
			if
				isMeadow
				or item.group == "litter"
				or (item.group == "plant" or item.group == "rubble") and isUsed[item.name]
			then
				local model = Instance.new("Model")
				model.Name = item.name
				model:SetAttribute("Grows", item.group == "plant")
				for _, mesh in item.meshes do
					local part = shown(item, mesh)
					part.CastShadow = item.group == "rubble"
					part.Parent = model
				end
				model.Parent = cover
			end
		end
		cover.Parent = ReplicatedStorage
		-- The looks of those colors.
		local colors = Instance.new("Folder")
		colors.Name = "Looks"
		for paint, look in looks do
			local copy = look:Clone()
			copy.Name = paint
			copy.Parent = colors
		end
		colors.Parent = folder
		folder.Parent = ReplicatedStorage
		return #folder:GetChildren() - 1
	end

	-- Needs the ground of the arena, because each thing goes down to it.
	function Wrecks.trails(yard: Model): number
		local kit = ServerStorage.ScrapyardKit
		local old = kit:FindFirstChild("Trails")
		if old then
			old:Destroy()
		end
		local trails = list.trails
		if not trails then
			return 0
		end
		local set = (yard :: any).Arena:GetAttribute("Middle")
		local middle: Vector3 = if typeof(set) == "Vector3" then set else yard:GetPivot().Position
		local folder = Instance.new("Folder")
		folder.Name = "Trails"
		for _, spot in trails.spots do
			local name = string.format("Slot%02d", spot.site)
			local slot = folder:FindFirstChild(name) or Instance.new("Folder")
			slot.Name = name
			slot.Parent = folder
			for wreck, groups in trails.kits do
				local own = slot:FindFirstChild(wreck) or Instance.new("Folder")
				own.Name = wreck
				own.Parent = slot
				local group: Item = {
					name = "Trail",
					group = "trail",
					material = "Metal",
					meshes = {},
					solid = {},
					scrap = {},
					small = groups[spot.group],
				}
				local model = build(group)
				model:PivotTo(CFrame.new(table.unpack(spot.at)) + middle)
				settle(model)
				model.Parent = own
			end
		end
		folder.Parent = kit
		return #trails.spots
	end

	function Wrecks.landmarks(yard: Model): number
		local arena = (yard :: any).Arena
		local set = arena:GetAttribute("Middle")
		local middle: Vector3 = if typeof(set) == "Vector3" then set else yard:GetPivot().Position
		local old = arena:FindFirstChild("Landmarks")
		if old then
			old:Destroy()
		end
		local folder = Instance.new("Folder")
		folder.Name = "Landmarks"
		local made: { [string]: Model } = {}
		for _, place in list.fixed do
			local key = `{place.piece} {place.tint} {place.bald} {place.shaded} {if place.ground
				then place.ground.color
				else ""}`
			if not made[key] then
				local item = table.clone(items[place.piece])
				item.ground = place.ground or item.ground
				if place.bald or place.shaded then
					item.meshes = table.clone(item.meshes)
					for index, mesh in item.meshes do
						if mesh.paint == "top" then
							item.meshes[index] = table.clone(mesh)
							item.meshes[index].paint = if place.shaded then "shaded" else "bald"
						end
					end
				end
				made[key] = build(item, place.tint)
			end
			local model = made[key]:Clone()
			if place.scale then
				for _, part in model:GetChildren() do
					if part:IsA("MeshPart") then
						part.Size *= vector(place.scale)
						part.Position *= vector(place.scale)
					end
				end
			end
			local at = CFrame.new(table.unpack(place.at)) + middle
			local group = items[place.piece].group
			if group == "rock" and place.scale and place.scale[1] < SMALL_BOULDER then
				model.ModelStreamingMode = Enum.ModelStreamingMode.Default
			end
			-- A rock that is set into a cliff already stands where it belongs.
			if not place.set and (group == "rock" or group == "tree") then
				at = seated(at, model, group ~= "rock", place.sink or 0)
			elseif group == "rubble" or group == "plant" then
				-- Grass is only 3 to 7 studs high: on a slope, a level group would sink on one side and hang on the other.
				at = laid(at, model)
			end
			model:PivotTo(at)
			settle(model)
			model.Parent = folder
		end
		if list.fillers then
			local fillers = Instance.new("Model")
			fillers.Name = "Fillers"
			for _, block in list.fillers do
				local part = Instance.new("Part")
				hidden(part)
				part.Material = Enum.Material.Metal
				part.Size = vector(block.size)
				part.Position = vector(block.at) + middle
				part.Parent = fillers
			end
			fillers.Parent = folder
		end
		-- What always stands in the arena has one backdrop for all of it, which has to reach players wherever they are.
		local always = Instance.new("Model")
		always.Name = "Backdrop"
		always.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
		for _, name in { "Ground", "Landmarks", "Giant1", "Giant2", "Trees", "Edge" } do
			local simple = backdrop(name, CFrame.new(middle))
			if simple then
				simple.Parent = always
			end
		end
		always.Parent = folder
		-- Players' devices only put small plants and stones on the ground of the arena.
		local cover = ReplicatedStorage:FindFirstChild("GroundCover")
		if cover then
			cover:SetAttribute("Middle", middle)
			cover:SetAttribute("Reach", yard:GetAttribute("ArenaApothem") or COVERED)
		end
		horizon(middle, yard:GetPivot().Position).Parent = folder
		folder.Parent = arena
		return #folder:GetChildren()
	end

	return Wrecks
end
