-- lune run tmp/bay-look/play/place.luau <new.rbxl from place.luau of tmp/giant-ring> <new file.rbxl>
-- Takes the speed test out of the test place and puts the light test of this folder in.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local from, to = process.args[1], process.args[2]
assert(from and to and not fs.isFile(to), "two paths needed: the test place, and a new file")
local HERE = "tmp/bay-look/play/"

local map = roblox.deserializePlace(fs.readFile(from))
local server = map:GetService("ServerScriptService")
local client = map:GetService("StarterPlayer"):FindFirstChild("StarterPlayerScripts")
server:FindFirstChild("RingTest"):Destroy()
client:FindFirstChild("RingTest"):Destroy()
for class, where in { Script = server, LocalScript = client, ModuleScript = map:GetService("ServerStorage") } do
	local made = roblox.Instance.new(class)
	made.Name = "LightTest"
	made.Source = fs.readFile(HERE .. class .. ".luau")
	made.Parent = where
end
fs.writeFile(to, roblox.serializePlace(map))
print("wrote", to)
