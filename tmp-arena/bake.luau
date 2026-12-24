-- Puts the new arena's scripts into a copy of a saved place.
-- lune run bake.luau <map.rbxl> <new file.rbxl>
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local from, to = process.args[1], process.args[2]
assert(from and to, "two paths needed: map, new file")
assert(not fs.isFile(to), "the new file already exists: " .. to)
local place = roblox.deserializePlace(fs.readFile(from))
local yard = place:GetService("Workspace"):FindFirstChild("SoloYard")
assert(yard and yard:FindFirstChild("Arena"), "this map has no SoloYard.Arena")
local storage = place:GetService("ServerStorage")
assert(not storage:FindFirstChild("NewArena"), "NewArena is already in this map")
local folder = roblox.Instance.new("Folder")
folder.Name = "NewArena"
for _, name in { "Ground", "Map", "Look", "Data1", "Data2", "Data3", "Data4", "Data5", "Data6" } do
	local script = roblox.Instance.new("ModuleScript")
	script.Name = name
	script.Source = fs.readFile(name .. ".luau")
	script.Parent = folder
end
folder.Parent = storage
print("in the arena today:")
for _, child in yard.Arena:GetChildren() do
	print("  ", child.Name, child.ClassName, #child:GetDescendants())
end
fs.writeFile(to, roblox.serializePlace(place))
print("wrote", to)
