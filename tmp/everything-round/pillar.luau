-- The pillar beside Dry Dock's arch seems to float on the weakest graphics level, because Roblox's simpler version of its
-- mesh has a gap. This draws it in full there. lune run tmp/everything-round/pillar.luau <dry-dock.rbxl> <new file.rbxl>
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local from, to = table.unpack(process.args)
assert(to and not fs.isFile(to), "needed: Dry Dock's file and a new file")
local place = roblox.deserializePlace(fs.readFile(from))
local found = 0
for _, thing in place:GetDescendants() do
	if thing:IsA("MeshPart") and string.find(tostring(thing.MeshId), "104761118236159", 1, true) then
		thing.RenderFidelity = roblox.Enum.RenderFidelity.Precise
		found += 1
	end
end
assert(found > 0, "no pillar found")
fs.writeFile(to, roblox.serializePlace(place))
print("pillar", found)
