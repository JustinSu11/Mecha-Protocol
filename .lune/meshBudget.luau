-- Counts the triangles and meshes in an exported model (.glb), and holds the meshes to the limits in docs/DESIGN.md.
-- Triangles have no limit. Justin decided that on 2026-12-19.
local serde = require("@lune/serde")

local Crates = require("../src/shared/Crates")
local LegSkin = require("../src/shared/LegSkin")
local Parts = require("../src/shared/Parts")

local MeshBudget = {}

export type Report = { triangles: number, meshes: number, bones: boolean, problems: { string } }

-- The most meshes in a part model. Legs and arms bend and the wheels of tracks turn, so they may have more.
local PART, LEG, TRACK = 6, 15, 12

-- The only parts that may have bones: showpieces of the Forbidden grade that move. Justin allowed it on 2026-12-22, for parts
-- named here. Only their full model has them, such as parts/ForbiddenEmp2Full.glb. Mechs carry the light one, without any.
local FULL = "^parts/([^/]+)Full%.glb$"
local SHOWPIECES: { [string]: boolean } = {
	ForbiddenBlink2 = true,
	ForbiddenEmp2 = true,
	ForbiddenHoverPad2 = true,
	ForbiddenRailgun = true,
	ForbiddenRamPlate2 = true,
	ForbiddenShield2 = true,
	ForbiddenThruster2 = true,
	ForbiddenWheel2 = true,
}

-- Map pieces, by the folder they are in.
local MAP: { [string]: number } = { small = 2, medium = 4, large = 12 }

-- Models that effects move around: the shells of mortars, missiles, the runes under a hover pad, the banners of a
-- launcher and the rubble around a small world.
local EFFECTS: { [string]: number } = {
	Shell = 1,
	FinnedShell = 1,
	Missile = 1,
	RuneCircle = 2,
	RuneFall = 2,
	WarBanner = 2,
	WorldRing = 1,
	WorldTrail = 1,
	HoleRubble = 1,
}

-- The most meshes for a file such as `parts/JunkCannon.glb`, `map/small/Barrel.glb`, `effects/Shell.glb` or
-- `crates/Rustbox.glb`, or nothing if it fits none of them.
function MeshBudget.limit(path: string): number?
	local size = string.match(path, "^map/(%l+)/[^/]+%.glb$")
	if size then
		return MAP[size]
	end
	local effect = string.match(path, "^effects/([^/]+)%.glb$")
	if effect then
		return EFFECTS[effect]
	end
	-- A crate is its body and its lid, such as crates/Kingpin.glb and crates/KingpinLid.glb. Each is held like a part.
	local crate = string.match(path, "^crates/([^/]+)%.glb$")
	if crate then
		local id = if Crates.list[crate] then crate else string.match(crate, "^(.+)Lid$")
		return if id and Crates.list[id] then PART else nil
	end
	local id = string.match(path, FULL) or string.match(path, "^parts/([^/]+)%.glb$")
	-- What has a model of its own for the left of a mech is the mirror image of the one for the right.
	id = id and (string.match(id, "^(%a+)Left$") or id)
	local part = id and Parts.list[id]
	if not part then
		return nil
	end
	local job = Parts.jobs[id]
	return if LegSkin.JOBS[job] or job == "Fist" then LEG elseif job == "Track" then TRACK else PART
end

-- A .glb is a 12 byte header, then chunks. The first chunk is JSON that describes the whole model.
local function description(bytes: string): any
	if #bytes < 20 or string.sub(bytes, 1, 4) ~= "glTF" then
		return nil
	end
	local length = string.unpack("<I4", bytes, 13)
	local ok, found = pcall(function()
		return serde.decode("json", string.sub(bytes, 21, 20 + length))
	end)
	return if ok and type(found) == "table" then found else nil
end

local function trianglesIn(model: any, primitive: any): number?
	-- 4 means plain triangles, and it is what a missing mode stands for.
	if (primitive.mode or 4) ~= 4 then
		return nil
	end
	local index = primitive.indices or primitive.attributes.POSITION
	local accessor = index and model.accessors and model.accessors[index + 1]
	return accessor and accessor.count // 3
end

function MeshBudget.read(bytes: string): Report
	local report: Report = { triangles = 0, meshes = 0, bones = false, problems = {} }
	local model = description(bytes)
	if not model then
		table.insert(report.problems, "isn't a readable .glb file")
		return report
	end
	-- Every copy in the file gets drawn, so every copy counts.
	for _, node in model.nodes or {} do
		local mesh = node.mesh and model.meshes[node.mesh + 1]
		for _, primitive in if mesh then mesh.primitives else {} do
			local triangles = trianglesIn(model, primitive)
			if triangles then
				report.triangles += triangles
			else
				table.insert(report.problems, "has a mesh that isn't made of plain triangles")
			end
			report.meshes += 1
		end
	end
	if report.meshes == 0 then
		table.insert(report.problems, "has no meshes")
	end
	if model.images and #model.images > 0 then
		table.insert(report.problems, "has textures")
	end
	report.bones = model.skins ~= nil and #model.skins > 0
	return report
end

-- Everything that keeps this file out of the game.
function MeshBudget.check(path: string, report: Report): { string }
	local problems = table.clone(report.problems)
	if report.bones and not SHOWPIECES[string.match(path, FULL) or ""] then
		table.insert(problems, "has bones")
	end
	local limit = MeshBudget.limit(path)
	if not limit then
		local places = "parts/<part ID>.glb, map/<small, medium or large>/<name>.glb, effects/<effect>.glb"
			.. " or crates/<crate ID>.glb with its crates/<crate ID>Lid.glb"
		table.insert(problems, `belongs in {places}`)
		return problems
	end
	if report.meshes > limit then
		table.insert(problems, `has {report.meshes} meshes, and the limit is {limit}`)
	end
	return problems
end

return MeshBudget
