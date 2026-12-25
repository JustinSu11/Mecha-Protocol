-- lune run old-models.luau PLACE.rbxl parts.txt OUT.rbxm : saves today's models of the parts in parts.txt (and their Full and Left models) to a
-- file, as the way back after the swap, and prints what PartModels holds. It only reads the place file.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local place, list, out = process.args[1], process.args[2], process.args[3]
local game = roblox.deserializePlace(fs.readFile(place))
local models = game:GetService("ReplicatedStorage"):FindFirstChild("PartModels")
assert(models, "this place has no PartModels")
local meshes = 0
for _, item in models:GetDescendants() do
	if item.ClassName == "MeshPart" then
		meshes += 1
	end
end
print(`{#models:GetChildren()} models, {meshes} meshes, {#models:GetDescendants()} descendants`)
if list and out then
	local found, missing = {}, {}
	for name in string.gmatch(fs.readFile(list), "%S+") do
		local model = models:FindFirstChild(name)
		if model then
			table.insert(found, model)
		else
			table.insert(missing, name)
		end
		for _, more in { "Full", "Left", "LeftFull" } do
			local other = models:FindFirstChild(name .. more)
			if other then
				table.insert(found, other)
			end
		end
	end
	fs.writeFile(out, roblox.serializeModel(found))
	print(`{#found} old models saved to {out}, without a model: {if #missing == 0 then "none" else table.concat(missing, " ")}`)
end
