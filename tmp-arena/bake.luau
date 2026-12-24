-- Puts the new arena's scripts into a copy of a saved place, with the game code from "rojo build" and the driving test.
-- lune run bake.luau <map.rbxl> <code.rbxl> <new file.rbxl>
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local from, codePath, to = process.args[1], process.args[2], process.args[3]
assert(from and codePath and to, "three paths needed: map, code, new file")
assert(not fs.isFile(to), "the new file already exists: " .. to)
local place = roblox.deserializePlace(fs.readFile(from))
local yard = place:GetService("Workspace"):FindFirstChild("SoloYard")
assert(yard and yard:FindFirstChild("Arena"), "this map has no SoloYard.Arena")
local storage = place:GetService("ServerStorage")
assert(not storage:FindFirstChild("NewArena"), "NewArena is already in this map")
local folder = roblox.Instance.new("Folder")
folder.Name = "NewArena"
for _, name in { "Ground", "Map", "Look", "Make", "Wrecks", "Data1", "Data2", "Data3", "Data4", "Data5", "Data6" } do
	local script = roblox.Instance.new("ModuleScript")
	script.Name = name
	script.Source = fs.readFile(name .. ".luau")
	script.Parent = folder
end
-- Roblox allows 200,000 letters in one value.
local LONG = 190000
local pack = roblox.Instance.new("Folder")
pack.Name = "Pack"
for _, file in fs.readDir("pack") do
	local text = fs.readFile("pack/" .. file)
	local item = roblox.Instance.new("Folder")
	item.Name = string.match(file, "^%w+")
	for index = 1, math.ceil(#text / LONG) do
		local value = roblox.Instance.new("StringValue")
		value.Name = tostring(index)
		value.Value = string.sub(text, (index - 1) * LONG + 1, index * LONG)
		value.Parent = item
	end
	item.Parent = pack
end
pack.Parent = folder
folder.Parent = storage
local code = roblox.deserializePlace(fs.readFile(codePath))
for _, path in
	{
		{ "ReplicatedStorage", "Shared" },
		{ "ServerScriptService", "Server" },
		{ "StarterPlayer", "StarterPlayerScripts", "Client" },
	}
do
	local new, parent = code:GetService(path[1]), place:GetService(path[1])
	for index = 2, #path do
		new = new:FindFirstChild(path[index])
		if index < #path then
			parent = parent:FindFirstChild(path[index])
		end
	end
	local old = parent:FindFirstChild(path[#path])
	if old then
		old:Destroy()
	end
	new:Clone().Parent = parent
	print("swapped", path[#path], #new:GetDescendants() + 1)
end
local server = place:GetService("ServerScriptService"):FindFirstChild("Server")
assert(
	string.find(server:FindFirstChild("LiftSites").Source, "FROM_RING = 580", 1, true),
	"this isn't the arena's code"
)
local function add(class, name, file, parent)
	local made = roblox.Instance.new(class)
	made.Name = name
	if file then
		made.Source = fs.readFile(file)
	end
	made.Parent = parent
	return made
end
local play = add("Folder", "ArenaPlay", nil, place:GetService("ReplicatedStorage"))
add("ModuleScript", "builds", "play/builds.luau", play)
add("ModuleScript", "paths", "play/paths.luau", play)
add("Script", "ArenaPlayServer", "play/server.luau", place:GetService("ServerScriptService"))
local scripts = place:GetService("StarterPlayer"):FindFirstChild("StarterPlayerScripts")
add("LocalScript", "ArenaPlayClient", "play/client.luau", scripts)
print("in the arena today:")
for _, child in yard.Arena:GetChildren() do
	print("  ", child.Name, child.ClassName, #child:GetDescendants())
end
fs.writeFile(to, roblox.serializePlace(place))
print("wrote", to)
