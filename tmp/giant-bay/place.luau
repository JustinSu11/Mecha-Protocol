-- Builds a local test place: a saved map with other scripts in it and the test.
-- lune run place.luau <map.rbxl> <code.rbxl from "rojo build"> <folder of the repo> <new file.rbxl> [load]
-- With "load" it becomes a speed test: 31 mechs of 33 cubes walk around the arena with the player's own.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local mapPath, codePath, repo, outPath, load = table.unpack(process.args)
assert(mapPath and codePath and repo and outPath, "four paths needed: map, code, repo, new file")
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

local here = repo .. "/tmp/giant-bay/"
local function add(class: string, name: string, path: string?, parent)
	local made = roblox.Instance.new(class)
	made.Name = name
	if path then
		made.Source = fs.readFile(path)
	end
	made.Parent = parent
	return made
end
local storage = map:GetService("ReplicatedStorage")
local trial = add("Folder", "BayTrial", nil, storage)
for _, name in { "giant_bay", "dock", "dock_meshes" } do
	add("ModuleScript", name, repo .. "/models/map/" .. name .. ".luau", trial)
end
for _, name in { "meshes", "setup", "builds" } do
	add("ModuleScript", name, here .. name .. ".luau", trial)
end
if load then
	local shared = storage:FindFirstChild("Shared")
	shared:FindFirstChild("LoadTestBuild").Source =
		"--!nocheck\nlocal builds = require(script.Parent.Parent.BayTrial.builds)\nreturn function() return table.clone(builds.giant) end\n"
	map:GetService("Workspace"):SetAttribute("MechTest", 31)
else
	add("Script", "BayTest", here .. "server.luau", map:GetService("ServerScriptService"))
	add("LocalScript", "BayTest", here .. "client.luau", at(map, { "StarterPlayer", "StarterPlayerScripts" }))
	local jobs = add("Folder", "Jobs", nil, trial)
	-- Roblox allows 200,000 letters in one value.
	local LONG = 190000
	for _, file in fs.readDir(here .. "jobs") do
		local text = fs.readFile(here .. "jobs/" .. file)
		local folder = add("Folder", string.match(file, "^%w+"), nil, jobs)
		for index = 1, math.ceil(#text / LONG) do
			local value = add("StringValue", tostring(index), nil, folder)
			value.Value = string.sub(text, (index - 1) * LONG + 1, index * LONG)
		end
	end
	print("meshes of", #jobs:GetChildren(), "pieces")
end
fs.writeFile(outPath, roblox.serializePlace(map))
print("wrote", outPath)
