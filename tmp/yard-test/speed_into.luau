-- Puts the speed test of the yard into a local copy of the game that has the new hangar and the code of the one version.
-- lune run tmp/yard-test/speed_into.luau <copy.rbxl> <new file.rbxl>
-- Run it in the folder of the repo. The test does nothing until Workspace.YardSpeed is set in Edit.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local from, to = process.args[1], process.args[2]
assert(to, "needed: the copy and the new file")
assert(not fs.isFile(to), "the new file already exists: " .. to)
local place = roblox.deserializePlace(fs.readFile(from))
local yard = place:GetService("Workspace"):FindFirstChild("SoloYard")
assert(yard and yard:GetAttribute("HangarMiddle"), "the copy doesn't have the new hangar")
local server = place:GetService("ServerScriptService")
local client = place:GetService("StarterPlayer"):FindFirstChild("StarterPlayerScripts")
assert(server:FindFirstChild("Server") and client and client:FindFirstChild("Client"), "the copy doesn't have the code")

local function add(class: string, name: string, path: string?, parent)
	local old = parent:FindFirstChild(name)
	if old then
		old:Destroy()
	end
	local item = roblox.Instance.new(class)
	item.Name = name
	if path then
		item.Source = fs.readFile(path)
	end
	item.Parent = parent
	return item
end
local trial = add("Folder", "YardTrial", nil, place:GetService("ReplicatedStorage"))
add("ModuleScript", "builds", "tmp/yard-test/builds.luau", trial)
add("ModuleScript", "giant_plan", "models/map/giant_plan.luau", trial)
add("Script", "YardSpeed", "tmp/yard-test/speed_server.luau", server)
add("LocalScript", "YardSpeed", "tmp/yard-test/speed_client.luau", client)
fs.writeFile(to, roblox.serializePlace(place))
print("wrote", to)
