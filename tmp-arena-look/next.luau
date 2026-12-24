-- Puts the new wrecks, the newest game code and the test into a copy of a file that has the new arena's ground.
-- lune run next.luau <new-arena-test-9.rbxl> <code.rbxl> <new file.rbxl>
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local from, codePath, to = process.args[1], process.args[2], process.args[3]
assert(from and codePath and to, "three paths needed: arena, code, new file")
assert(not fs.isFile(to), "the new file already exists: " .. to)
local place = roblox.deserializePlace(fs.readFile(from))
local code = roblox.deserializePlace(fs.readFile(codePath))
local shared, server = place:GetService("ReplicatedStorage"), place:GetService("ServerScriptService")
local storage, scripts =
	place:GetService("ServerStorage"), place:GetService("StarterPlayer"):FindFirstChild("StarterPlayerScripts")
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

-- The arena's scripts and its lists.
local folder = storage:FindFirstChild("NewArena")
assert(folder, "this file has no arena")
for _, name in { "Map", "Look", "Make", "Wrecks", "Assets" } do
	add("ModuleScript", name, name .. ".luau", folder)
end
for _, name in { "FarPack", "FarTest" } do
	local old = folder:FindFirstChild(name)
	if old then
		old:Destroy()
	end
end
-- Roblox allows 200,000 letters in one value.
local LONG = 190000
local pack = add("Folder", "Pack", nil, folder)
for _, name in { "list", "ids" } do
	local text = fs.readFile(name .. ".json")
	local item = add("Folder", name, nil, pack)
	for index = 1, math.ceil(#text / LONG) do
		local value = roblox.Instance.new("StringValue")
		value.Name = tostring(index)
		value.Value = string.sub(text, (index - 1) * LONG + 1, index * LONG)
		value.Parent = item
	end
end
-- The player's side of the earlier tests made its own wrecks. Uploaded ones reach it by themselves.
local old = shared:FindFirstChild("ArenaLooks")
if old then
	old:Destroy()
end

-- The game's code, with its own start switched off, and the test.
put(shared, code:GetService("ReplicatedStorage"):FindFirstChild("Shared"):Clone())
put(server, code:GetService("ServerScriptService"):FindFirstChild("Server"):Clone())
put(scripts, code:GetService("StarterPlayer"):FindFirstChild("StarterPlayerScripts"):FindFirstChild("Client"):Clone())
assert(shared.Shared:FindFirstChild("Pace"), "this code has no faster mechs")
assert(shared.Shared:FindFirstChild("SmallThings"), "this code has no small things that break")
assert(server.Server:FindFirstChild("ArenaWays"), "this code has no bots that plan their way")
server.Server.Main.Disabled = true
scripts.Client.Main.Disabled = true
local play = add("Folder", "ArenaPlay", nil, shared)
for _, name in { "builds", "paths", "scenes" } do
	add("ModuleScript", name, `play/{name}.luau`, play)
end
add("Script", "ArenaPlayServer", "play/server.luau", server)
add("LocalScript", "ArenaPlayClient", "play/client.luau", scripts)

-- What is left of the wrecks from before.
local workspace = place:GetService("Workspace")
local arena = workspace:FindFirstChild("SoloYard").Arena
for _, name in { "Landmarks", "Layout" } do
	local group = arena:FindFirstChild(name)
	if group then
		group:Destroy()
	end
end
for _, model in storage.ScrapyardKit.Modules:GetChildren() do
	model:Destroy()
end
workspace:SetAttribute("ArenaTrial", true)
workspace:SetAttribute("ArenaSkip", nil)
fs.writeFile(to, roblox.serializePlace(place))
print("wrote", to)
