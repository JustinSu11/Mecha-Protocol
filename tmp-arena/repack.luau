-- Puts new arena scripts and new wrecks into a copy of a file that already has the arena and the driving test.
-- lune run repack.luau <arena.rbxl> <new file.rbxl>
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local from, to = process.args[1], process.args[2]
assert(from and to, "two paths needed: arena, new file")
assert(not fs.isFile(to), "the new file already exists: " .. to)
local place = roblox.deserializePlace(fs.readFile(from))
local folder = place:GetService("ServerStorage"):FindFirstChild("NewArena")
assert(folder, "this file has no arena")
for _, name in { "Ground", "Map", "Look", "Make", "Wrecks", "Data1", "Data2", "Data3", "Data4", "Data5", "Data6" } do
	folder:FindFirstChild(name).Source = fs.readFile(name .. ".luau")
end
-- Roblox allows 200,000 letters in one value.
local LONG = 190000
folder:FindFirstChild("Pack"):Destroy()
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
-- The player's side makes the wrecks once more, because what is made in memory doesn't reach it.
local shared = place:GetService("ReplicatedStorage")
local old = shared:FindFirstChild("ArenaLooks")
if old then
	old:Destroy()
end
local looks = roblox.Instance.new("Folder")
looks.Name = "ArenaLooks"
for _, name in { "Make", "Wrecks", "Pack" } do
	folder:FindFirstChild(name):Clone().Parent = looks
end
looks.Parent = shared
local scripts = place:GetService("StarterPlayer"):FindFirstChild("StarterPlayerScripts")
scripts:FindFirstChild("ArenaPlayClient").Source = fs.readFile("play/client.luau")
place:GetService("ServerScriptService"):FindFirstChild("ArenaPlayServer").Source = fs.readFile("play/server.luau")
place:GetService("Workspace"):SetAttribute("ArenaSkip", true)
fs.writeFile(to, roblox.serializePlace(place))
print("wrote", to)
