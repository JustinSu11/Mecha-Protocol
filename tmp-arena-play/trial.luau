-- Makes the file for this test out of a copy of the game's place: the newest code with its own start switched off, and the
-- test. The arena isn't in it yet, the plugin ArenaPlace.rbxmx builds it in Studio like in the real place.
-- lune run trial.luau <copy of the place.rbxl> <code.rbxl> <new file.rbxl>
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local from, codePath, to = process.args[1], process.args[2], process.args[3]
assert(from and codePath and to, "three paths needed: place, code, new file")
assert(not fs.isFile(to), "the new file already exists: " .. to)
local place = roblox.deserializePlace(fs.readFile(from))
local code = roblox.deserializePlace(fs.readFile(codePath))
local shared, server = place:GetService("ReplicatedStorage"), place:GetService("ServerScriptService")
local storage, scripts =
	place:GetService("ServerStorage"), place:GetService("StarterPlayer"):FindFirstChild("StarterPlayerScripts")
local workspace = place:GetService("Workspace")

-- What earlier tests left in this copy.
local gone = {}
for _, holder in { shared, server, storage, scripts, workspace, place:GetService("StarterGui") } do
	for _, item in holder:GetChildren() do
		if string.match(item.Name, "^Alpha") or item.Name == "DockTest" or string.match(item.Name, "^Arena") then
			table.insert(gone, item.Name)
			item:Destroy()
		end
	end
end
print("taken out:", if #gone > 0 then table.concat(gone, ", ") else "nothing")

local function put(parent, item)
	local old = parent:FindFirstChild(item.Name)
	if old then
		old:Destroy()
	end
	item.Parent = parent
	return item
end
local function add(class, name, file, parent)
	local made = roblox.Instance.new(class)
	made.Name = name
	if file then
		made.Source = fs.readFile(file)
	end
	return put(parent, made)
end
put(shared, code:GetService("ReplicatedStorage"):FindFirstChild("Shared"):Clone())
put(server, code:GetService("ServerScriptService"):FindFirstChild("Server"):Clone())
put(scripts, code:GetService("StarterPlayer"):FindFirstChild("StarterPlayerScripts"):FindFirstChild("Client"):Clone())
assert(shared.Shared:FindFirstChild("Pace"), "this code has no faster mechs")
assert(shared.Shared:FindFirstChild("SmallThings"), "this code has no small things that break")
assert(scripts.Client:FindFirstChild("ArenaEdge"), "this code has no closing edge")
server.Server.Main.Disabled = true
scripts.Client.Main.Disabled = true
for _, holder in { server, scripts } do
	for _, item in holder:GetDescendants() do
		if (item.ClassName == "Script" or item.ClassName == "LocalScript") and not item.Disabled then
			item.Disabled = true
			print("also switched off:", item:GetFullName())
		end
	end
end

local folder = add("Folder", "NewArena", nil, storage)
add("ModuleScript", "Map", "Map.luau", folder)
add("ModuleScript", "Look", "Look.luau", folder)
local play = add("Folder", "ArenaPlay", nil, shared)
for _, name in { "builds", "paths", "scenes", "critic" } do
	add("ModuleScript", name, `play/{name}.luau`, play)
end
add("Script", "ArenaPlayServer", "play/server.luau", server)
add("LocalScript", "ArenaPlayClient", "play/client.luau", scripts)

-- The first lets the plugin build in this copy, the second starts the test in Play.
workspace:SetAttribute("MechaArenaCopy", true)
workspace:SetAttribute("ArenaTrial", true)
workspace:SetAttribute("ArenaSkip", nil)
fs.writeFile(to, roblox.serializePlace(place))
print("wrote", to)
