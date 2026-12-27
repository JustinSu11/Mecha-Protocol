-- Puts Dry Dock's new far view into its place file: the pillar beside the arch had a gap below its head.
-- lune run tmp/everything-round/pillar.luau <dry-dock.rbxl> <new file.rbxl> <new asset ID>
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

-- `dry_dock.FarLandmarks` in models/assets.json. 138136955694117 is an old one of the first arena, not this.
local OLD, WRONG = "131252627956298", "138136955694117"
local from, to, new = table.unpack(process.args)
assert(new and string.match(new, "^%d+$") and not fs.isFile(to), "needed: Dry Dock's file, a new file, the new ID")
local place = roblox.deserializePlace(fs.readFile(from))
local found = 0
for _, thing in place:GetDescendants() do
	if thing:IsA("SpecialMesh") then
		local id = tostring(thing.MeshId)
		assert(
			not string.find(id, WRONG, 1, true),
			"this file shows the first arena's far view: " .. thing:GetFullName()
		)
		if string.find(id, OLD, 1, true) then
			thing.MeshId = `rbxassetid://{new}`
			found += 1
			print("swapped", thing:GetFullName())
		end
	end
end
assert(found > 0, "Dry Dock's far view isn't in this file")
fs.writeFile(to, roblox.serializePlace(place))
