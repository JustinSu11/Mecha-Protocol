-- Puts new game code and the driving test into a copy of the saved arena, and switches the game's own scripts off.
-- lune run replay.luau <new-arena-test-5.rbxl> <code.rbxl> <new file.rbxl>
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local from, codePath, to = process.args[1], process.args[2], process.args[3]
assert(from and codePath and to, "three paths needed: arena, code, new file")
assert(not fs.isFile(to), "the new file already exists: " .. to)
local place = roblox.deserializePlace(fs.readFile(from))
local code = roblox.deserializePlace(fs.readFile(codePath))
local function put(parent, item)
	local old = parent:FindFirstChild(item.Name)
	if old then
		old:Destroy()
	end
	item.Parent = parent
end
local shared, server = place:GetService("ReplicatedStorage"), place:GetService("ServerScriptService")
local scripts = place:GetService("StarterPlayer"):FindFirstChild("StarterPlayerScripts")
put(shared, code:GetService("ReplicatedStorage"):FindFirstChild("Shared"):Clone())
put(server, code:GetService("ServerScriptService"):FindFirstChild("Server"):Clone())
put(scripts, code:GetService("StarterPlayer"):FindFirstChild("StarterPlayerScripts"):FindFirstChild("Client"):Clone())
assert(shared.Shared:FindFirstChild("Pace"), "this code has no faster mechs")
assert(server.Server:FindFirstChild("ArenaWays"), "this code has no bots that plan their way")
server.Server.Main.Disabled = true
scripts.Client.Main.Disabled = true
local function add(class, name, file, parent)
	local made = roblox.Instance.new(class)
	made.Name = name
	if file then
		made.Source = fs.readFile(file)
	end
	put(parent, made)
	return made
end
local play = add("Folder", "ArenaPlay", nil, shared)
add("ModuleScript", "builds", "play/builds.luau", play)
add("ModuleScript", "paths", "play/paths.luau", play)
add("Script", "ArenaPlayServer", "play/server.luau", server)
add("LocalScript", "ArenaPlayClient", "play/client.luau", scripts)
add("ModuleScript", "Look", "Look.luau", place:GetService("ServerStorage").NewArena)
-- Every player keeps all wrecks, so they stand on the horizon as well.
local kept = 0
local arena = place:GetService("Workspace"):FindFirstChild("SoloYard").Arena
for _, folder in { "Landmarks", "Layout" } do
	for _, model in arena:FindFirstChild(folder):GetChildren() do
		model.ModelStreamingMode = roblox.Enum.ModelStreamingMode.Persistent
		kept += 1
	end
end
place:GetService("Workspace"):SetAttribute("ArenaTrial", true)
fs.writeFile(to, roblox.serializePlace(place))
print("wrote", to, "with", kept, "wrecks that every player keeps")
