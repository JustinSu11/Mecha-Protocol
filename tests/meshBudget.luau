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

-- Triangles are counted and never limited, however many there are.
for _, path in { "parts/JunkFrame.glb", "parts/JunkLeg.glb", "map/small/Barrel.glb", "effects/Shell.glb" } do
	assert(passes(path, glb(500000, 1)), `{path} is held to a number of triangles`)
end

-- The most meshes of each kind of model.
local most = {
	["parts/JunkFrame.glb"] = 6,
	["parts/ForbiddenCannon.glb"] = 6,
	["parts/JunkWheel.glb"] = 6,
	["parts/JunkLeg.glb"] = 15,
	["parts/ColossusTrack.glb"] = 12,
	["map/small/Barrel.glb"] = 2,
	["map/medium/Car.glb"] = 4,
	["map/large/Crane.glb"] = 12,
	["effects/Shell.glb"] = 1,
	["effects/FinnedShell.glb"] = 1,
	["effects/Missile.glb"] = 1,
	["crates/Rustbox.glb"] = 6,
	["crates/KingpinLid.glb"] = 6,
}
for path, meshes in most do
	assert(passes(path, glb(100, meshes)), `{path} fails at its limit`)
	assert(not passes(path, glb(100, meshes + 1)), `{path} passes over its limit`)
end

assert(not passes("effects/NoSuchEffect.glb", glb(1, 1)), "an unknown effect")
-- Only the six crates of the game, by their IDs, and their lids.
assert(not passes("crates/WardenCrate.glb", glb(1, 1)), "a crate's file name instead of its ID")
assert(not passes("crates/NoSuchCrate.glb", glb(1, 1)), "an unknown crate")
assert(not passes("crates/Lid.glb", glb(1, 1)), "a lid of nothing")
assert(not passes("crates/RustboxLidLid.glb", glb(1, 1)), "a lid of a lid")
assert(not passes("map/huge/Crane.glb", glb(1, 1)) and not passes("parts/NoSuchPart.glb", glb(1, 1)), "wrong place")
assert(not passes("parts/JunkFrame.fbx", glb(1, 1)), "only .glb can be counted")
assert(not passes("parts/JunkFrame.glb", "not a model"), "not a model")
assert(not passes("parts/JunkFrame.glb", glb(1, 0)), "nothing in it")
assert(not passes("parts/JunkFrame.glb", glb(1, 1, { images = { { uri = "a.png" } } })), "textures")
assert(not passes("parts/JunkFrame.glb", glb(1, 1, { skins = { { joints = { 0 } } } })), "bones")
-- Justin allowed bones on 2026-12-22, only for the showpieces that are named, and with no more meshes than other parts.
local boned = { skins = { { joints = { 0 } } } }
-- Mechs carry a light model without any, so only the full one has them.
assert(passes("parts/ForbiddenEmp2Full.glb", glb(1, 6, boned)), "the lightning dragon has bones")
assert(passes("parts/ForbiddenBlink2Full.glb", glb(1, 6, boned)), "the ice wolf has bones")
assert(not passes("parts/ForbiddenEmp2Full.glb", glb(1, 7, boned)), "a showpiece has at most 6 meshes")
assert(not passes("parts/ForbiddenEmp2.glb", glb(1, 1, boned)), "the light dragon has no bones")
assert(passes("parts/ForbiddenEmp2.glb", glb(1, 6)), "the light dragon fits")
assert(not passes("parts/ForbiddenEmpFull.glb", glb(1, 1, boned)), "other Forbidden parts have no bones")
assert(not passes("parts/ForbiddenEmp.glb", glb(1, 1, boned)), "other Forbidden parts have no bones")
local strip = { { primitives = { { attributes = { POSITION = 0 }, indices = 1, mode = 5 } } } }
assert(not passes("parts/JunkFrame.glb", glb(1, 1, { meshes = strip })), "triangle strips can't be counted like this")

-- The command itself, on real files.
local folder = "build/modelCheck"
if fs.isDir(folder) then
	fs.removeDir(folder)
end
fs.writeDir(`{folder}/map/small`)
assert(not process.exec("lune", { "run", "models", folder }).ok, "an empty folder isn't a pass")
fs.writeFile(`{folder}/map/small/Barrel.glb`, glb(50000, 1))
local good = process.exec("lune", { "run", "models", folder })
assert(good.ok and string.find(good.stdout, "50000 triangles", 1, true), good.stdout .. good.stderr)
fs.writeFile(`{folder}/map/small/Bloated.glb`, glb(1, 3))
local bad = process.exec("lune", { "run", "models", folder })
assert(not bad.ok and string.find(bad.stdout, "has 3 meshes", 1, true), bad.stdout .. bad.stderr)
fs.removeDir(folder)

print("ok: triangles are counted, and mesh limits for part models, map pieces, effects and crates")
