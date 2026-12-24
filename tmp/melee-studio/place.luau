-- Builds a local test place: an older saved map with these scripts in it.
-- lune run tmp/melee-studio/place.luau <map.rbxl> <code.rbxl from "rojo build"> <new file.rbxl> <duels|look|play>
-- "play" is the usual game without any test in it.
-- Run it in the folder of the repo.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")

local mapPath, codePath, outPath, mode = table.unpack(process.args)
assert(mode == "duels" or mode == "look" or mode == "play", "needed: map, code, new file, and duels, look or play")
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
	-- Buzzsaw and Gorilla get a cloaking part, only in this test place.
	local ready = at(map, { "ReplicatedStorage", "Shared", "ReadyBuilds" })
	local source = ready.Source
	for last, cloak in
		{
			['{ id = "JunkBlade", parent = 9, cell = { x = -2, y = 0, z = 1 }, face = 3 },'] = '{ id = "JunkCloak", parent = 1, cell = { x = -1, y = 1, z = -1 }, face = 1 },',
			['{ id = "JunkFist", parent = 6, cell = { x = -4, y = 1, z = 1 }, face = 3 },'] = '{ id = "JunkCloak", parent = 8, cell = { x = -1, y = 4, z = -1 }, face = 1 },',
		}
	do
		local from, to = string.find(source, last, 1, true)
		assert(from and to, "ReadyBuilds changed: " .. last)
		source = string.sub(source, 1, to) .. "\n" .. cloak .. string.sub(source, to + 1)
	end
	ready.Source = source
	for _, name in { "MeleeTest", "MechTest", "BotTest" } do
		map:GetService("Workspace"):SetAttribute(name, nil)
	end
	fs.writeFile(outPath, roblox.serializePlace(map))
	print("wrote", outPath, mode)
	process.exit(0)
end

local builds = require("./builds")
local test = roblox.Instance.new("Script")
test.Name = "MeleeTest"
test.Source = fs.readFile("tmp/melee-studio/test.server.luau")
local list = roblox.Instance.new("StringValue")
list.Name = "Builds"
list.Value = serde.encode("json", builds)
list.Parent = test
test.Parent = map:GetService("ServerScriptService")
local world = map:GetService("Workspace")
world:SetAttribute("MeleeTest", mode)
world:SetAttribute("MechTest", 0)
world:SetAttribute("BotTest", 0)
local look = roblox.Instance.new("LocalScript")
look.Name = "MeleeLook"
look.Source = fs.readFile("tmp/melee-studio/look.client.luau")
look.Parent = at(map, { "StarterPlayer", "StarterPlayerScripts" })
fs.writeFile(outPath, roblox.serializePlace(map))
print("wrote", outPath, mode)
