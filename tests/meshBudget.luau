--!strict
local fs = require("@lune/fs")
local process = require("@lune/process")
local serde = require("@lune/serde")

local MeshBudget = require("../.lune/meshBudget")

-- A .glb with one mesh of this many triangles, placed `copies` times.
local function glb(triangles: number, copies: number, extra: { [string]: unknown }?): string
	local model: { [string]: unknown } = {
		asset = { version = "2.0" },
		accessors = { { count = 8 }, { count = triangles * 3 } },
		meshes = { { primitives = { { attributes = { POSITION = 0 }, indices = 1 } } } },
		nodes = table.create(copies, { mesh = 0 }),
	}
	for key, value in extra or {} do
		model[key] = value
	end
	local json = serde.encode("json", model)
	json ..= string.rep(" ", -#json % 4)
	return "glTF" .. string.pack("<I4I4I4", 2, 20 + #json, #json) .. "JSON" .. json
end

local function passes(path: string, bytes: string): boolean
	return #MeshBudget.check(path, MeshBudget.read(bytes)) == 0
end

local report = MeshBudget.read(glb(120, 3))
assert(report.triangles == 360 and report.meshes == 3 and #report.problems == 0, "every copy counts")

assert(passes("parts/JunkFrame.glb", glb(1000, 1)), "a frame at its limit")
assert(not passes("parts/JunkFrame.glb", glb(1001, 1)), "a frame over its limit")
assert(passes("parts/ForbiddenCannon.glb", glb(4000, 1)), "weapons may have more")
assert(not passes("parts/ForbiddenCannon.glb", glb(4001, 1)), "a weapon over its limit")
assert(passes("parts/JunkWheel.glb", glb(2000, 1)) and not passes("parts/JunkWheel.glb", glb(2001, 1)), "a wheel")
assert(passes("parts/JunkLeg.glb", glb(100, 15)) and not passes("parts/JunkLeg.glb", glb(100, 16)), "leg meshes")
assert(passes("parts/JunkWheel.glb", glb(9, 6)) and not passes("parts/JunkWheel.glb", glb(9, 7)), "wheel meshes")

assert(passes("map/small/Barrel.glb", glb(300, 1)) and not passes("map/small/Barrel.glb", glb(301, 1)), "small")
assert(passes("map/medium/Car.glb", glb(1500, 1)) and not passes("map/medium/Car.glb", glb(1501, 1)), "medium")
assert(passes("map/large/Crane.glb", glb(8000, 1)) and not passes("map/large/Crane.glb", glb(8001, 1)), "large")

assert(not passes("map/huge/Crane.glb", glb(1, 1)) and not passes("parts/NoSuchPart.glb", glb(1, 1)), "wrong place")
assert(not passes("parts/JunkFrame.fbx", glb(1, 1)), "only .glb can be counted")
assert(not passes("parts/JunkFrame.glb", "not a model"), "not a model")
assert(not passes("parts/JunkFrame.glb", glb(1, 0)), "nothing in it")
assert(not passes("parts/JunkFrame.glb", glb(1, 1, { images = { { uri = "a.png" } } })), "textures")
assert(not passes("parts/JunkFrame.glb", glb(1, 1, { skins = { { joints = { 0 } } } })), "bones")
local strip = { { primitives = { { attributes = { POSITION = 0 }, indices = 1, mode = 5 } } } }
assert(not passes("parts/JunkFrame.glb", glb(1, 1, { meshes = strip })), "triangle strips can't be counted like this")

-- The command itself, on real files.
local folder = "build/modelCheck"
if fs.isDir(folder) then
	fs.removeDir(folder)
end
fs.writeDir(`{folder}/map/small`)
assert(not process.exec("lune", { "run", "models", folder }).ok, "an empty folder isn't a pass")
fs.writeFile(`{folder}/map/small/Barrel.glb`, glb(300, 1))
local good = process.exec("lune", { "run", "models", folder })
assert(good.ok, good.stdout .. good.stderr)
fs.writeFile(`{folder}/map/small/Bloated.glb`, glb(50000, 1))
local bad = process.exec("lune", { "run", "models", folder })
assert(not bad.ok and string.find(bad.stdout, "has 50000 triangles", 1, true), bad.stdout .. bad.stderr)
fs.removeDir(folder)

print("ok: triangle and mesh limits for part models and map pieces")
