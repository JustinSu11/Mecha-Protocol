-- Builds the plugin: lune run tmp/everything-round/code/make.luau <old code.rbxl> <new code.rbxl> <commit> <CodeSwap.rbxm>
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local Swap = require("./swap")

local oldPath, newPath, commit, outPath = table.unpack(process.args)
assert(outPath, "needed: old code, new code, commit and new file")
local old = roblox.deserializePlace(fs.readFile(oldPath))
local new = roblox.deserializePlace(fs.readFile(newPath))
local here = "tmp/everything-round/code/"

local plugin = roblox.Instance.new("Script")
plugin.Name = "CodeSwap"
plugin.Source = fs.readFile(here .. "main.luau")
local swap = roblox.Instance.new("ModuleScript")
swap.Name, swap.Source, swap.Parent = "Swap", fs.readFile(here .. "swap.luau"), plugin
local function text(name: string, value: string)
	local made = roblox.Instance.new("StringValue")
	made.Name, made.Value, made.Parent = name, value, plugin
end
-- The old commit had no joining screen yet, so its folder may be missing.
text("Before", serde.encode("json", Swap.read(old)))
text("After", serde.encode("json", Swap.read(new)))
text("Commit", commit)
local pack = roblox.Instance.new("Folder")
pack.Name, pack.Parent = "Pack", plugin
local scripts, sleeping = 0, 0
for _, path in Swap.FOLDERS do
	local spot = new:GetService(path[1])
	for index = 2, #path do
		spot = assert(spot:FindFirstChild(path[index]), path[index] .. " is missing in the new code")
	end
	local copy = spot:Clone()
	local all = copy:GetDescendants()
	table.insert(all, copy)
	for _, item in all do
		if item:IsA("LuaSourceContainer") then
			scripts += 1
		end
		if item:IsA("BaseScript") then
			assert(not item.Disabled, item.Name .. " is switched off in the code")
			item.Disabled = true
			sleeping += 1
		end
	end
	copy.Parent = pack
end
fs.writeFile(outPath, roblox.serializeModel({ plugin }))
print(`wrote {outPath}: {scripts} scripts, {sleeping} of them asleep, {#fs.readFile(outPath) // 1024} KB`)
