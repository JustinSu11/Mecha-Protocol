-- Builds a local test place: an older saved map with these scripts in it, and data stores that live in memory.
-- lune run tmp/outfit-test/place.luau <map.rbxl> <code.rbxl from "rojo build"> <new file.rbxl>
-- Run it in the folder of the repo.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local mapPath, codePath, outPath = table.unpack(process.args)
assert(mapPath and codePath and outPath, "needed: map, code and new file")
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
for _, path in { { "ServerScriptService" }, { "StarterPlayer", "StarterPlayerScripts" } } do
	for _, thing in at(map, path):GetChildren() do
		if thing.Name ~= "Server" and thing.Name ~= "Client" then
			print("leftover, taken out:", thing.Name)
			thing:Destroy()
		end
	end
end

local function add(class: string, name: string, file: string, parent)
	local made = roblox.Instance.new(class)
	made.Name = name
	made.Source = fs.readFile("tmp/outfit-test/" .. file)
	made.Parent = parent
	return made
end
local scripts = map:GetService("ServerScriptService")
add("ModuleScript", "MemoryStores", "stores.luau", scripts)
local count = 0
for _, item in at(map, { "ServerScriptService", "Server" }):GetDescendants() do
	if string.find(item.ClassName, "Script", 1, true) then
		local source, changed = string.gsub(
			item.Source,
			'game:GetService%("DataStoreService"%)',
			'require(game:GetService("ServerScriptService").MemoryStores)'
		)
		if changed > 0 then
			item.Source = source
			count += 1
		end
		-- In a local file SubscribeAsync never answers, and the server's start waits for it.
		local quiet, muted = string.gsub(
			item.Source,
			'game:GetService%("MessagingService"%)',
			'require(game:GetService("ServerScriptService").MemoryStores)'
		)
		if muted > 0 then
			item.Source = quiet
		end
	end
end
print("scripts that use the memory stores:", count)
assert(count >= 8, "some scripts still use the real data stores")
add("Script", "OutfitProbe", "probe.server.luau", scripts)
add("LocalScript", "OutfitProbe", "probe.client.luau", at(map, { "StarterPlayer", "StarterPlayerScripts" }))
fs.writeFile(outPath, roblox.serializePlace(map))
print("wrote", outPath)
