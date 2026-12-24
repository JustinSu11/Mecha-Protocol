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
-- The new lift places reach closer to the ring than today's (this change comes into the game with the new arena).
local sites = place:GetService("ServerScriptService"):FindFirstChild("Server"):FindFirstChild("LiftSites")
local code, changed = string.gsub(sites.Source, "local FROM_RING = %d+", "local FROM_RING = 580")
assert(changed == 1, "LiftSites has no FROM_RING")
sites.Source = code
print("in the arena today:")
for _, child in yard.Arena:GetChildren() do
	print("  ", child.Name, child.ClassName, #child:GetDescendants())
end
fs.writeFile(to, roblox.serializePlace(place))
print("wrote", to)
