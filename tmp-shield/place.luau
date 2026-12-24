-- Builds a local test place: an older saved map with this branch's scripts and the shield test in it. Run it from the
-- folder that holds tmp-shield.
-- lune run tmp-shield/place.luau <map.rbxl> <code.rbxl from "rojo build"> <new file.rbxl>
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local mapPath, codePath, outPath = process.args[1], process.args[2], process.args[3]
assert(mapPath and codePath and outPath, "three paths needed: map, code, new file")
assert(not fs.isFile(outPath), "the new file already exists: " .. outPath)
local map = roblox.deserializePlace(fs.readFile(mapPath))
local code = roblox.deserializePlace(fs.readFile(codePath))

local function at(place, path: { string })
	local spot = place:GetService(path[1])
	for index = 2, #path do
		spot = spot and spot:FindFirstChild(path[index])
	end
	return spot
end

for _, path in
	{
		{ "ReplicatedStorage", "Shared" },
		{ "ServerScriptService", "Server" },
		{ "StarterPlayer", "StarterPlayerScripts", "Client" },
	}
do
	local name = table.concat(path, ".")
	local new = assert(at(code, path), name .. " is missing in the code file")
	local old = at(map, path)
	if old then
		old:Destroy()
	end
	local parent = assert(at(map, { table.unpack(path, 1, #path - 1) }), name .. " has no parent in the map")
	local copy = new:Clone()
	copy.Parent = parent
	assert(#copy:GetDescendants() == #new:GetDescendants(), name .. " was not copied whole")
	print("swapped", name, #copy:GetDescendants() + 1)
end
for _, extra in
	{
		{ "Script", "tmp-shield/server.luau", map:GetService("ServerScriptService") },
		{
			"LocalScript",
			"tmp-shield/client.luau",
			map:GetService("StarterPlayer"):FindFirstChild("StarterPlayerScripts"),
		},
	}
do
	local script = roblox.Instance.new(extra[1])
	script.Name = "ShieldTest"
	script.Source = fs.readFile(extra[2])
	script.Parent = extra[3]
	print("added", extra[2])
end
fs.writeFile(outPath, roblox.serializePlace(map))
print("wrote", outPath)
