-- Makes a speed test out of any local test place: every mech gets a shield, and it comes back 3 seconds after it broke.
-- lune run comb-studio/shields-into.luau <any local test place.rbxl> <new file.rbxl>
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local patches = require("./patches")

local fromPath, outPath = process.args[1], process.args[2]
assert(fromPath and outPath, "two paths needed: the test place and the new file")
assert(not fs.isFile(outPath), "the new file already exists: " .. outPath)
local map = roblox.deserializePlace(fs.readFile(fromPath))
patches.at(map, { "StarterPlayer", "StarterPlayerScripts", "Client", "Honeycombs" })
patches.pictures(map)
patches.shields(map)
fs.writeFile(outPath, roblox.serializePlace(map))
print("wrote", outPath)
