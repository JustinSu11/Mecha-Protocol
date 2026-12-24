-- Lists every part of some pieces of a saved map, without Studio.
-- lune run dump.luau <map.rbxl> <new file.tsv> <path in Workspace, such as SoloYard/Perimeter/Fence01>...
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local map = roblox.deserializePlace(fs.readFile(process.args[1]))
local lines = {}
for index = 3, #process.args do
	local spot = map:GetService("Workspace")
	for name in string.gmatch(process.args[index], "[^/]+") do
		spot = assert(spot:FindFirstChild(name), "missing " .. process.args[index])
	end
	for _, part in { spot, table.unpack(spot:GetDescendants()) } do
		if part:IsA("BasePart") then
			local numbers = {}
			for _, number in { part.CFrame:GetComponents() } do
				table.insert(numbers, string.format("%.3f", number))
			end
			for _, axis in { "X", "Y", "Z" } do
				table.insert(numbers, string.format("%.3f", part.Size[axis]))
			end
			local solid = if part.CanCollide then "solid" else "open"
			table.insert(lines, table.concat({ process.args[index], part:GetFullName(), part.ClassName, solid, table.concat(numbers, ",") }, "\t"))
		end
	end
end
fs.writeFile(process.args[2], table.concat(lines, "\n"))
print(#lines, "parts written")
