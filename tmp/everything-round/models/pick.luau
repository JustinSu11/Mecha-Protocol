-- Writes the script that looks for what the shared place has and a local map file doesn't. It only reads the map file.
-- lune run tmp/everything-round/models/pick.luau <map.rbxl> <new script.luau>
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local mapPath, outPath = table.unpack(process.args)
assert(mapPath and outPath, "needed: map and new script")
local map = roblox.deserializePlace(fs.readFile(mapPath))
local signSource = fs.readFile("tmp/everything-round/models/sign.luau")
local sign, FOLDERS = luau.load(signSource .. "\nreturn sign, FOLDERS")()

local lines = {}
for _, path in FOLDERS do
	local folder = map:GetService(path[1]):FindFirstChild(path[2])
	local models = if folder then folder:GetChildren() else {}
	print(`{path[2]}: {if folder then #models else "not there"}`)
	for _, model in models do
		table.insert(lines, `{path[2]}/{model.Name}={sign(model)}`)
	end
end
local reader = fs.readFile("tmp/everything-round/models/read.luau")
local first, last = string.find(reader, "--[[SIGN AND LIST]]", 1, true)
assert(first, "read.luau has no place for the list")
fs.writeFile(
	outPath,
	string.sub(reader, 1, first - 1)
		.. signSource
		.. "local LIST = [[\n"
		.. table.concat(lines, "\n")
		.. "\n]]\n"
		.. string.sub(reader, last + 1)
)
print(`{#lines} models of the map file are in {outPath}`)
