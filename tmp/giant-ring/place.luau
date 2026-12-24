-- Builds a local test place for the speed of the hangar.
-- lune run tmp/giant-ring/place.luau <map.rbxl> <code.rbxl from "rojo build"> <new file.rbxl> <old|new>
-- "old" keeps the hangar of the map, "new" gets the scripts that build the new one. Run it in the folder of the repo.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")

local mapPath, codePath, outPath, mode = table.unpack(process.args)
assert(mode == "old" or mode == "new", "needed: map, code, new file, and old or new")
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
	local copy = new:Clone()
	copy.Parent = assert(at(map, { table.unpack(path, 1, #path - 1) }), name .. " has no parent in the map")
	assert(#copy:GetDescendants() == #new:GetDescendants(), name .. " was not copied whole")
end

local function add(class: string, name: string, source: string?, parent)
	local made = roblox.Instance.new(class)
	made.Name = name
	if source then
		made.Source = source
	end
	made.Parent = parent
	return made
end
local HERE = "tmp/giant-ring/"
local trial = add("Folder", "RingTrial", nil, map:GetService("ReplicatedStorage"))
add("ModuleScript", "builds", fs.readFile(HERE .. "builds.luau"), trial)
add("Script", "RingTest", fs.readFile(HERE .. "server.luau"), map:GetService("ServerScriptService"))
add("LocalScript", "RingTest", fs.readFile(HERE .. "client.luau"), at(map, { "StarterPlayer", "StarterPlayerScripts" }))
map:GetService("Workspace"):SetAttribute("RingTrial", mode)
if mode == "new" then
	add("ModuleScript", "setup", fs.readFile(HERE .. "setup.luau"), trial)
	for _, name in { "giant_ring", "giant_bay", "giant_practice", "giant_outside", "dock", "dock_meshes" } do
		add("ModuleScript", name, fs.readFile("models/map/" .. name .. ".luau"), trial)
	end
	-- The uploaded meshes, by name.
	local lines = { "return {" }
	for name, id in serde.decode("json", fs.readFile("models/assets.json")) do
		if string.match(name, "^Dock") or string.match(name, "^Lift") or string.match(name, "^Bay") then
			table.insert(lines, string.format("\t[%q] = %d,", name, id))
		end
	end
	table.insert(lines, "}")
	add("ModuleScript", "ids", table.concat(lines, "\n"), trial)
	print(#lines - 2, "uploaded meshes")
end
fs.writeFile(outPath, roblox.serializePlace(map))
print("wrote", outPath)
