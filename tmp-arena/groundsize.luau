-- How large a place file is that holds only the ground: takes everything else out of a copy.
-- lune run groundsize.luau <place.rbxl> <new file.rbxl>
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local from, to = process.args[1], process.args[2]
assert(from and to, "two paths needed: place, new file")
assert(not fs.isFile(to), "the new file already exists: " .. to)
local whole = fs.readFile(from)
local place = roblox.deserializePlace(whole)
for _, service in place:GetChildren() do
	for _, child in service:GetChildren() do
		if child.ClassName ~= "Terrain" and child.ClassName ~= "Camera" then
			child:Destroy()
		end
	end
end
local bare = roblox.serializePlace(place)
fs.writeFile(to, bare)
print(string.format("whole file %.1f MB, only the ground %.1f MB", #whole / 1e6, #bare / 1e6))
