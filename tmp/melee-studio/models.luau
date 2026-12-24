-- Copies the models of the cloaking parts from one local place into others.
-- lune run tmp/melee-studio/models.luau <look.rbxl, saved after the plugin built them> <place.rbxl>...
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local function models(place): any
	local storage = place:GetService("ReplicatedStorage")
	return assert(storage:FindFirstChild("PartModels"), "PartModels is missing")
end
local paths = table.clone(process.args)
local from = models(roblox.deserializePlace(fs.readFile(table.remove(paths, 1) :: string)))
for _, path in paths do
	local place = roblox.deserializePlace(fs.readFile(path))
	local to, count = models(place), 0
	for _, model in from:GetChildren() do
		if string.find(model.Name, "Cloak") then
			local old = to:FindFirstChild(model.Name)
			if old then
				old:Destroy()
			end
			model:Clone().Parent = to
			count += 1
		end
	end
	assert(count == 18, `{count} models instead of 18`)
	fs.writeFile(path, roblox.serializePlace(place))
	print(`{path}: {count} models`)
end
