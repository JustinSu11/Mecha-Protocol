-- Puts the timed scripts into a copy of a map. lune run place.luau <map.rbxl> <code.rbxl> <new.rbxl>
local fs, process, roblox = require("@lune/fs"), require("@lune/process"), require("@lune/roblox")
local mapPath, codePath, outPath = table.unpack(process.args)
assert(not fs.isFile(outPath), "the new file already exists: " .. outPath)
local map, code = roblox.deserializePlace(fs.readFile(mapPath)), roblox.deserializePlace(fs.readFile(codePath))
local function parentOf(place, path: { string })
	local spot = place:GetService(path[1])
	for index = 2, #path - 1 do
		spot = spot:FindFirstChild(path[index])
	end
	return spot
end
for _, path in
	{
		{ "ReplicatedFirst", "Join" },
		{ "ReplicatedStorage", "Shared" },
		{ "ServerScriptService", "Server" },
		{ "StarterPlayer", "StarterPlayerScripts", "Client" },
	}
do
	local to, name = parentOf(map, path), path[#path]
	local old = to:FindFirstChild(name)
	if old then
		old:Destroy()
	end
	parentOf(code, path):FindFirstChild(name):Clone().Parent = to
end
-- What an earlier test left.
for _, path in { { "ServerScriptService", "" }, { "StarterPlayer", "StarterPlayerScripts", "" } } do
	for _, thing in parentOf(map, path):GetChildren() do
		if string.match(thing.Name, "Watch$") then
			thing:Destroy()
		end
	end
end
fs.writeFile(outPath, roblox.serializePlace(map))
print("wrote", outPath)
