--!nonstrict
-- Puts the new game code and the flying test into a copy of any saved place of the game, switches the game's own
-- scripts off and keeps the map. Run it in this folder:
-- lune run replay.luau <saved place.rbxl> <code.rbxl from "rojo build"> <new file.rbxl>
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local from, codePath, to = process.args[1], process.args[2], process.args[3]
assert(from and codePath and to, "three paths needed: saved place, code, new file")
assert(not fs.isFile(to), "the new file already exists: " .. to)
local place = roblox.deserializePlace(fs.readFile(from))
local code = roblox.deserializePlace(fs.readFile(codePath))

local function swap(service, path)
	local parent, source = place:GetService(service), code:GetService(service)
	for index = 1, #path - 1 do
		local below = parent:FindFirstChild(path[index])
		if not below then
			below = roblox.Instance.new(path[index])
			below.Parent = parent
		end
		parent, source = below, source:FindFirstChild(path[index])
	end
	local name = path[#path]
	local new = assert(source:FindFirstChild(name), name .. " is missing in the code file")
	local old = parent:FindFirstChild(name)
	if old then
		old:Destroy()
	end
	local copy = new:Clone()
	copy.Parent = parent
	assert(#copy:GetDescendants() == #new:GetDescendants(), name .. " was not copied whole")
	print("swapped", service, name, #copy:GetDescendants() + 1)
	return copy
end

-- Scripts that an earlier test left in the saved place would run too.
for _, service in { "ServerScriptService", "ReplicatedFirst", "StarterPlayer", "StarterGui", "Workspace" } do
	for _, item in place:GetService(service):GetDescendants() do
		if item:IsA("Script") or item:IsA("LocalScript") then
			item.Disabled = true
		end
	end
end
local shared = swap("ReplicatedStorage", { "Shared" })
local server = swap("ServerScriptService", { "Server" })
local client = swap("StarterPlayer", { "StarterPlayerScripts", "Client" })
assert(shared:FindFirstChild("Airborne") and shared.Parts.Source:find("JunkRotor"), "this code has no flying mechs")
server.Main.Disabled = true
client.Main.Disabled = true

local function add(class, name, file, parent)
	local made = roblox.Instance.new(class)
	made.Name = name
	if file then
		made.Source = fs.readFile(file)
	end
	local old = parent:FindFirstChild(name)
	if old then
		old:Destroy()
	end
	made.Parent = parent
	return made
end
local play = add("Folder", "FlyPlay", nil, place:GetService("ReplicatedStorage"))
add("ModuleScript", "builds", "play/builds.luau", play)
add("Script", "FlyPlayServer", "play/server.luau", place:GetService("ServerScriptService"))
local scripts = place:GetService("StarterPlayer"):FindFirstChild("StarterPlayerScripts")
add("LocalScript", "FlyPlayClient", "play/client.luau", scripts)

place:GetService("StarterPlayer").EnableMouseLockOption = false
place:GetService("Players").CharacterAutoLoads = true
local workspace = place:GetService("Workspace")
workspace:SetAttribute("FlyTrial", true)
-- Attributes of earlier tests.
for _, name in { "ArenaTrial", "MechTest", "BotTest" } do
	workspace:SetAttribute(name, nil)
end
fs.writeFile(to, roblox.serializePlace(place))
print("wrote", to)
