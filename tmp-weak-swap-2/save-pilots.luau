-- lune run save-pilots.luau PLACE.rbxl OUT.rbxm : takes ServerStorage.PilotLooks out of a saved place file. It only reads the place file.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local game = roblox.deserializePlace(fs.readFile(process.args[1]))
local looks = game:GetService("ServerStorage"):FindFirstChild("PilotLooks")
assert(looks, "this place has no PilotLooks")
for _, look in looks:GetChildren() do
	local worn, meshes = look:FindFirstChild("Workwear"), 0
	for _, item in if worn then worn:GetChildren() else {} do
		meshes += if item.ClassName == "MeshPart" and item.MeshId ~= "" then 1 else 0
	end
	print(`{look.Name}: {meshes} worn meshes, {#look:GetDescendants()} descendants`)
end
fs.writeFile(process.args[2], roblox.serializeModel({ looks }))
print(`saved to {process.args[2]}`)
