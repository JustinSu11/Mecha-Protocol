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
		return assert(ids[`{map}.{name}`] or ids[name], `models/assets.json has no ID for {name}`)
	end
	local function content(name: string): Content
		return Content.fromAssetId(id(name))
	end
	-- Roblox sometimes doesn't answer for one of the many meshes. A second try gets it.
	local function patient<T>(name: string, load: () -> T): T
		for attempt = 1, 5 do
			local ok, result = pcall(load)
			if ok then
				return result
			end
			task.wait(attempt)
		end
		error(`{name} ({id(name)}) doesn't load`)
	end

	local base = patient("WreckColor", function(): SurfaceAppearance
		return AssetService:CreateSurfaceAppearanceAsync({
			ColorMap = content("WreckColor"),
			NormalMap = content("WreckNormal"),
			RoughnessMap = content("WreckRough"),
			MetalnessMap = content("WreckMetal"),
		})
	end)
	-- The picture's alpha says where there is paint. Only that takes the color.
	base.AlphaMode = Enum.AlphaMode.TintMask
	local looks: { [string]: SurfaceAppearance } = {}
	for paint, hex in list.paints do
		local look = base:Clone()
		look.Color = Color3.fromHex(hex)
		looks[paint] = look
	end
	-- The stadium wall has two pictures of its own: its crowd, and a still on its big screens.
	for paint, name in { crowd = "StadiumCrowd", screen = "StadiumScreen" } do
		looks[paint] = patient(name, function(): SurfaceAppearance
			return AssetService:CreateSurfaceAppearanceAsync({ ColorMap = content(name) })
		end)
	end

	local meshes: { [string]: MeshPart } = {}
	for _, model in list.models do
		-- Mechs touch the rocks themselves. The wrecks have solid shapes of their own.
		local collision = Enum.CollisionFidelity.Box
		if model.name == "Arch" then
			-- A mech walks through it.
			collision = Enum.CollisionFidelity.PreciseConvexDecomposition
		elseif model.group == "rock" then
			collision = Enum.CollisionFidelity.Hull
		end
		for _, mesh in model.meshes do
			meshes[mesh.name] = patient(mesh.name, function(): MeshPart
				return AssetService:CreateMeshPartAsync(content(mesh.name), {
					CollisionFidelity = collision,
					-- Far away, a player's device draws the mesh with fewer triangles.
					RenderFidelity = Enum.RenderFidelity.Automatic,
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
