-- lune run data.luau <folder with the texts> <folder with the scripts> <out.rbxm>
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local from, scripts, out = table.unpack(process.args)
local top = roblox.Instance.new("Folder")
top.Name = "KingpinTest"
local data = roblox.Instance.new("Folder")
data.Name, data.Parent = "Data", top
local LONG = 190000
for _, file in fs.readDir(from) do
	local text, folder = fs.readFile(from .. "/" .. file), roblox.Instance.new("Folder")
	folder.Name, folder.Parent = file:gsub("%.txt$", ""), data
	local index = 0
	for at = 1, #text, LONG do
		index += 1
		local value = roblox.Instance.new("StringValue")
		value.Name, value.Value, value.Parent = tostring(index), text:sub(at, at + LONG - 1), folder
	end
end
for _, name in { "player", "make", "study", "run" } do
	local module = roblox.Instance.new("ModuleScript")
	module.Name, module.Source, module.Parent = name, fs.readFile(scripts .. "/" .. name .. ".luau"), top
end
fs.writeFile(out, roblox.serializeModel({ top }))
print("wrote", out)
