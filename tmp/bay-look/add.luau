-- lune run tmp/bay-look/add.luau <bay.rbxl from place.luau of tmp/giant-bay> <new file.rbxl>
-- Adds the pieces, pictures and scripts of this folder to the test place.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local from, to = process.args[1], process.args[2]
assert(from and to and not fs.isFile(to), "two paths needed: the test place, and a new file")
local HERE = "tmp/bay-look/"
local LONG = 190000 -- Roblox allows 200,000 letters in one value.

local map = roblox.deserializePlace(fs.readFile(from))
local function add(class, name, parent)
	local made = roblox.Instance.new(class)
	made.Name = name
	made.Parent = parent
	return made
end
local box = add("Folder", "BayLook", map:GetService("ReplicatedStorage"))
for name, path in
	{
		look = HERE .. "look.luau",
		make = HERE .. "make.luau",
		view = HERE .. "view.luau",
		scene = HERE .. "scene.luau",
		gunner = HERE .. "gunner.luau",
		station = "models/map/station.luau",
		bay_look = "models/map/bay_look.luau",
	}
do
	add("ModuleScript", name, box).Source = fs.readFile(path)
end
for _, file in fs.readDir(HERE .. "data") do
	local text = fs.readFile(HERE .. "data/" .. file)
	local folder = add("Folder", string.match(file, "^[%w_]+"), box)
	for index = 1, math.ceil(#text / LONG) do
		add("StringValue", tostring(index), folder).Value = string.sub(text, (index - 1) * LONG + 1, index * LONG)
	end
end
fs.writeFile(to, roblox.serializePlace(map))
print("wrote", to, "with", #box:GetChildren(), "items")
