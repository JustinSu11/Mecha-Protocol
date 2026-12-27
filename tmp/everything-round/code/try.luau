-- Tries the plugin's work on a place file, without Studio: lune run tmp/everything-round/code/try.luau <CodeSwap.rbxm> <old code.rbxl> <new file.rbxl>
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local Swap = require("./swap")
local plugin = roblox.deserializeModel(fs.readFile(process.args[1]))[1]
local place = roblox.deserializePlace(fs.readFile(process.args[2]))
local before, after = serde.decode("json", plugin.Before.Value), serde.decode("json", plugin.After.Value)
assert(Swap.compare(place, before, print) == 0, "The old code isn't recognized")
-- One changed letter and one stray have to show.
local module = place:GetService("ReplicatedStorage").Shared:GetChildren()[5]
local source = module.Source
module.Source = source .. " "
local stray = roblox.Instance.new("Folder")
stray.Name, stray.Parent = "Stray", place:GetService("ServerScriptService").Server
assert(Swap.compare(place, before, print) == 2, "A change isn't noticed")
module.Source = source
Swap.put(place, plugin.Pack)
assert(Swap.compare(place, after, print) == 0, "The new code isn't in whole")
local asleep = 0
for _, item in place:GetDescendants() do
	if item:IsA("BaseScript") and item.Disabled then
		asleep += 1
	end
end
assert(asleep == 0, "A script stayed asleep")
fs.writeFile(process.args[3], roblox.serializePlace(place))
print("TRY ok")
