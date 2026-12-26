-- Takes this test out of its file again, so the next round can build on the place with the new arena in it. The code stays, and
-- starts by itself as in the game.
-- lune run clean.luau <new-arena-test-11.rbxl> <everything-arena.rbxl>
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local from, to = process.args[1], process.args[2]
assert(from and to, "two paths needed: the test's file, the new file")
assert(not fs.isFile(to), "the new file already exists: " .. to)
local place = roblox.deserializePlace(fs.readFile(from))
local shared, server = place:GetService("ReplicatedStorage"), place:GetService("ServerScriptService")
local storage, scripts =
	place:GetService("ServerStorage"), place:GetService("StarterPlayer"):FindFirstChild("StarterPlayerScripts")
local workspace = place:GetService("Workspace")

local yard = workspace:FindFirstChild("SoloYard")
assert(yard and yard.Arena:GetAttribute("Middle"), "the new arena isn't in this file")
assert(
	not storage:FindFirstChild("ArenaBefore"),
	"the old arena is still kept in this file, set MechaArena to done first"
)
for _, item in
	{
		storage:FindFirstChild("NewArena"),
		shared:FindFirstChild("ArenaPlay"),
		server:FindFirstChild("ArenaPlayServer"),
		scripts:FindFirstChild("ArenaPlayClient"),
	}
do
	item:Destroy()
end
for _, holder in { server.Server, scripts.Client } do
	for _, item in holder:GetDescendants() do
		if item.ClassName == "Script" or item.ClassName == "LocalScript" then
			item.Disabled = false
			print("starts again:", item:GetFullName())
		end
	end
end
for name in workspace:GetAttributes() do
	if string.match(name, "^Arena") or string.match(name, "^View") or string.match(name, "^MechaArena") then
		workspace:SetAttribute(name, nil)
		print("attribute removed:", name)
	end
end
fs.writeFile(to, roblox.serializePlace(place))
print("wrote", to)
