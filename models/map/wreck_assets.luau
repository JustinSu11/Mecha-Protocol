-- The meshes and the looks of the arena's wrecks from their asset IDs, the way wrecks.luau wants them:
--
--   local meshes, looks = require(folder.wreck_assets)(list, ids)
--   local wrecks = require(folder.wrecks)(list, meshes, looks)
--
-- list: wrecks.json. ids: models/assets.json. Run it in Studio, once for each place that gets the wrecks.
local AssetService = game:GetService("AssetService")

type Mesh = { name: string, paint: string? }
type List = { models: { { group: string, meshes: { Mesh } } }, paints: { [string]: string } }

return function(list: List, ids: { [string]: number })
	local function content(name: string): Content
		return Content.fromAssetId(assert(ids[name], `models/assets.json has no ID for {name}`))
	end

	local base = AssetService:CreateSurfaceAppearanceAsync({
		ColorMap = content("WreckColor"),
		NormalMap = content("WreckNormal"),
		RoughnessMap = content("WreckRough"),
		MetalnessMap = content("WreckMetal"),
	})
	-- The picture's alpha says where there is paint. Only that takes the color.
	base.AlphaMode = Enum.AlphaMode.TintMask
	local looks: { [string]: SurfaceAppearance } = {}
	for paint, hex in list.paints do
		local look = base:Clone()
		look.Color = Color3.fromHex(hex)
		looks[paint] = look
	end

	local meshes: { [string]: MeshPart } = {}
	for _, model in list.models do
		-- Mechs touch the rocks themselves. The wrecks have solid shapes of their own.
		local collision = if model.group == "rock" then Enum.CollisionFidelity.Hull else Enum.CollisionFidelity.Box
		for _, mesh in model.meshes do
			meshes[mesh.name] = AssetService:CreateMeshPartAsync(content(mesh.name), {
				CollisionFidelity = collision,
				-- Far away, a player's device draws the mesh with fewer triangles.
				RenderFidelity = Enum.RenderFidelity.Automatic,
			})
		end
	end
	return meshes, looks
end
