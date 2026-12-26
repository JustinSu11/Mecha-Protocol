-- The meshes and the looks of the arena's wrecks from their asset IDs, the way wrecks.luau wants them:
--
--   local meshes, looks, far = require(folder.wreck_assets)(list, ids)
--   local wrecks = require(folder.wrecks)(list, meshes, looks, far)
--
-- list: wrecks.json. ids: models/assets.json. Run it in Studio, once for each place that gets the wrecks. A map after the first
-- also hands over its name, such as "glacier": what every map has in its own shape is in ids as "glacier.FarGround".
local AssetService = game:GetService("AssetService")

type Mesh = { name: string, paint: string? }
type Far = { name: string, picture: string, scale: number, middle: { number } }
type List = {
	models: { { group: string, meshes: { Mesh } } },
	paints: { [string]: string },
	far: { Far },
}

return function(list: List, ids: { [string]: number }, map: string?)
	local function id(name: string): number
		-- In brackets, because assert also returns its message, and Content.fromAssetId doesn't take a second value.
		return (assert(ids[`{map}.{name}`] or ids[name], `models/assets.json has no ID for {name}`))
	end
	local function content(name: string): Content
		return Content.fromAssetId(id(name))
	end
	-- Roblox sometimes doesn't answer for one of the many meshes. A second try gets it.
	local function patient<T>(name: string, load: () -> T): T
		local problem: unknown = nil
		for attempt = 1, 5 do
			local ok, result = pcall(load)
			if ok then
				return result
			end
			problem = result
			task.wait(attempt)
		end
		error(`{name} ({id(name)}) doesn't load: {problem}`)
	end

	-- AssetService:CreateSurfaceAppearanceAsync only takes pictures made in memory. Uploaded ones are set like this, which a plugin
	-- and Studio's command bar may do.
	local function picture(name: string): string
		return `rbxassetid://{id(name)}`
	end
	local base = Instance.new("SurfaceAppearance")
	base.ColorMap = picture("WreckColor")
	base.NormalMap = picture("WreckNormal")
	base.RoughnessMap = picture("WreckRough")
	base.MetalnessMap = picture("WreckMetal")
	-- The picture's alpha says where there is paint. Only that takes the color.
	base.AlphaMode = Enum.AlphaMode.TintMask
	local looks: { [string]: SurfaceAppearance } = {}
	-- The crushed cars have a sheet of their own, with real views of six cars (cars_sheet in wreck_textures.py). It has no
	-- pictures for rough and metal: old paint in the dust shines nowhere.
	local cars = Instance.new("SurfaceAppearance")
	cars.ColorMap = picture("WreckCars")
	cars.NormalMap = picture("WreckCarsNormal")
	cars.AlphaMode = Enum.AlphaMode.TintMask
	for paint, hex in list.paints do
		local look = (if string.find(paint, "^auto_") then cars else base):Clone()
		look.Color = Color3.fromHex(hex)
		if paint == "auto_shade" or paint == "auto_core" then
			-- Cars deep in a heap are flat pictures. Without their bright windows they stay in the dark: with Overlay, the glass
			-- shows the part's own color (GLASS in wrecks.luau).
			look.AlphaMode = Enum.AlphaMode.Overlay
		end
		looks[paint] = look
	end
	-- The stadium wall has pictures of its own: its crowd, and the stills on its big screens. The crowd's alpha says who wears
	-- the color of the sector (SECTIONS in wrecks.luau).
	local own = { crowd = "StadiumCrowd", fans = "StadiumCrowd" }
	for index = 1, 4 do
		own[`screen{index}`] = `StadiumScreen{index}`
	end
	for paint, name in own do
		local look = Instance.new("SurfaceAppearance")
		look.ColorMap = picture(name)
		look.AlphaMode = if string.find(paint, "^screen") then Enum.AlphaMode.Overlay else Enum.AlphaMode.TintMask
		looks[paint] = look
	end

	local meshes: { [string]: MeshPart } = {}
	for _, model in list.models do
		-- Mechs touch the rocks themselves. The wrecks have solid shapes of their own.
		local collision = Enum.CollisionFidelity.Box
		if model.name == "Arch" then
			-- A mech walks through it.
			collision = Enum.CollisionFidelity.PreciseConvexDecomposition
		elseif string.find(model.name, "Face", 1, true) == 1 then
			-- A piece of a cliff has steps, and shots go over the lower ones.
			collision = Enum.CollisionFidelity.Default
		elseif model.group == "rock" then
			collision = Enum.CollisionFidelity.Hull
		end
		-- The simplest version of a mesh is a crumpled one. On the lowest graphics that is what a player saw of the steel walls and the
		-- giant, even right in front of them. These are few, so they always keep their shape. The heaps of cars are too heavy for that.
		-- The rocks are set into the cliffs so that these keep a sharp shape far away, so they keep theirs too. Of a bush or a tuft of
		-- grass, the simpler versions leave a few flat splinters as large as a car.
		local isKept = model.group == "wall"
			or model.group == "rock"
			or model.group == "plant"
			or model.group == "fixed" and model.name ~= "ScrapHeap"
		for _, mesh in model.meshes do
			meshes[mesh.name] = patient(mesh.name, function(): MeshPart
				return AssetService:CreateMeshPartAsync(content(mesh.name), {
					CollisionFidelity = collision,
					-- Far away, a player's device draws the mesh with fewer triangles.
					RenderFidelity = if isKept then Enum.RenderFidelity.Precise else Enum.RenderFidelity.Automatic,
				})
			end)
		end
	end

	-- The far backdrop (arena_far.py), for phones that don't draw anything real beyond 500 studs. Only a SpecialMesh gets as
	-- large as the arena.
	local far: { [string]: SpecialMesh } = {}
	for _, item in list.far do
		local mesh = Instance.new("SpecialMesh")
		mesh.MeshType = Enum.MeshType.FileMesh
		mesh.MeshId = `rbxassetid://{id(item.name)}`
		mesh.TextureId = `rbxassetid://{id(item.picture)}`
		mesh.Scale = Vector3.one * item.scale
		mesh.Offset = Vector3.new(table.unpack(item.middle))
		far[item.name] = mesh
	end
	return meshes, looks, far
end
