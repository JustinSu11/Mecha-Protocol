-- Builds a local test place: an older saved map with these scripts in it.
-- lune run tmp/balance-studio/place.luau <map.rbxl> <code.rbxl from "rojo build"> <new file.rbxl> <lanes|arena|play>
-- "play" is the usual game without any test in it.
-- Run it in the folder of the repo.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")

local mapPath, codePath, outPath, mode = table.unpack(process.args)
assert(mode == "lanes" or mode == "arena" or mode == "play", "needed: map, code, new file, and lanes, arena or play")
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
-- Whatever an earlier test left in the map.
for _, thing in map:GetService("ServerScriptService"):GetChildren() do
	if thing.Name ~= "Server" then
		print("leftover in ServerScriptService, taken out:", thing.Name)
		thing:Destroy()
	end
end

if mode == "play" then
	for _, name in { "BalanceTest", "MechTest", "BotTest" } do
		map:GetService("Workspace"):SetAttribute(name, nil)
	end
	fs.writeFile(outPath, roblox.serializePlace(map))
	print("wrote", outPath, mode)
	process.exit(0)
end

local builds = require("./builds")
local ready = require("../../src/shared/ReadyBuilds")
for _, entry in ready.list do
	builds[string.lower(entry.name)] = entry.build
end
local test = roblox.Instance.new("Script")
test.Name = "BalanceTest"
test.Source = fs.readFile("tmp/balance-studio/test.server.luau")
local list = roblox.Instance.new("StringValue")
list.Name = "Builds"
list.Value = serde.encode("json", builds)
list.Parent = test
test.Parent = map:GetService("ServerScriptService")
local world = map:GetService("Workspace")
world:SetAttribute("BalanceTest", mode)
world:SetAttribute("MechTest", 0)
world:SetAttribute("BotTest", if mode == "arena" then 10 else 0)
fs.writeFile(outPath, roblox.serializePlace(map))
print("wrote", outPath, mode)
