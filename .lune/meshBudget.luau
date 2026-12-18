-- Counts the triangles and meshes in an exported model (.glb) and holds them to the limits in docs/DESIGN.md.
local serde = require("@lune/serde")

local LegSkin = require("../src/shared/LegSkin")
local Parts = require("../src/shared/Parts")

local MeshBudget = {}

export type Report = { triangles: number, meshes: number, problems: { string } }
export type Limit = { triangles: number, meshes: number }

-- Part models, by kind. Legs bend, so they have their own line.
local HEAVY: Limit = { triangles = 4000, meshes = 6 }
local LEG: Limit = { triangles = 4000, meshes = 15 }
local LIGHT: Limit = { triangles = 1000, meshes = 6 }
local USUAL: Limit = { triangles = 2000, meshes = 6 }

-- Map pieces, by the folder they are in.
local MAP: { [string]: Limit } = {
	small = { triangles = 300, meshes = 2 },
	medium = { triangles = 1500, meshes = 4 },
	large = { triangles = 8000, meshes = 12 },
}

-- The limit for a file such as `parts/JunkCannon.glb` or `map/small/Barrel.glb`, or nothing if it fits neither.
function MeshBudget.limit(path: string): Limit?
	local size = string.match(path, "^map/(%l+)/[^/]+%.glb$")
	if size then
		return MAP[size]
	end
	local id = string.match(path, "^parts/([^/]+)%.glb$")
	local part = id and Parts.list[id]
	if not part then
		return nil
	elseif LegSkin.JOBS[Parts.jobs[id]] then
		return LEG
	elseif part.kind == "Weapon" or part.kind == "Cpu" then
		return HEAVY
	elseif part.kind == "Structure" then
		return LIGHT
	end
	return USUAL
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
	local report: Report = { triangles = 0, meshes = 0, problems = {} }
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
	if model.skins and #model.skins > 0 then
		table.insert(report.problems, "has bones")
	end
	return report
end

-- Everything that keeps this file out of the game.
function MeshBudget.check(path: string, report: Report): { string }
	local problems = table.clone(report.problems)
	local limit = MeshBudget.limit(path)
	if not limit then
		table.insert(problems, "belongs in parts/<part ID>.glb or map/<small, medium or large>/<name>.glb")
		return problems
	end
	if report.triangles > limit.triangles then
		table.insert(problems, `has {report.triangles} triangles, and the limit is {limit.triangles}`)
	end
	if report.meshes > limit.meshes then
		table.insert(problems, `has {report.meshes} meshes, and the limit is {limit.meshes}`)
	end
	return problems
end

return MeshBudget
