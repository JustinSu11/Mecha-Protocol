-- Lists what stands at or behind the hangar ring of a saved map, without Studio.
-- lune run survey.luau <map.rbxl> <new file.txt>
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local mapPath, outPath = table.unpack(process.args)
local map = roblox.deserializePlace(fs.readFile(mapPath))
local FROM = 3190
local DEPTH = 4

type Group = { count: number, meshes: number, near: number, far: number, low: number, high: number, at: any, wide: number, class: string }
local groups: { [string]: Group } = {}
local function visit(item, names: { string }, class: string)
	if item:IsA("BasePart") and not item:IsA("Terrain") then
		local at, half = item.CFrame.Position, item.Size / 2
		local far = math.sqrt(at.X ^ 2 + at.Z ^ 2)
		local round = math.sqrt(half.X ^ 2 + half.Y ^ 2 + half.Z ^ 2)
		if far + round >= FROM then
			local key = table.concat(names, "/", 1, math.min(#names, DEPTH))
			local group = groups[key]
				or { count = 0, meshes = 0, near = math.huge, far = 0, low = math.huge, high = -math.huge, x = 0, z = 0, class = class }
			groups[key] = group
			group.count += 1
			group.meshes += if item:IsA("MeshPart") then 1 else 0
			group.near, group.far = math.min(group.near, far - round), math.max(group.far, far + round)
			-- Half the height of a turned box.
			local up = math.abs(item.CFrame.RightVector.Y) * half.X
				+ math.abs(item.CFrame.UpVector.Y) * half.Y
				+ math.abs(item.CFrame.LookVector.Y) * half.Z
			group.low, group.high = math.min(group.low, at.Y - up), math.max(group.high, at.Y + up)
			group.x += at.X
			group.z += at.Z
		end
	end
	for _, child in item:GetChildren() do
		local deeper = table.clone(names)
		table.insert(deeper, child.Name)
		visit(child, deeper, if #deeper <= DEPTH then child.ClassName else class)
	end
end
visit(map:GetService("Workspace"), {}, "")

local lines = {}
for key, group in groups do
	local x, z = group.x / group.count, group.z / group.count
	table.insert(
		lines,
		string.format(
			"%s\t%s\tparts %d\tmeshes %d\tradius %d to %d\theight %d to %d\tmiddle %d, %d\tangle %.1f",
			key,
			group.class,
			group.count,
			group.meshes,
			group.near,
			group.far,
			group.low,
			group.high,
			x,
			z,
			math.deg(math.atan2(x, z)) % 360
		)
	)
end
table.sort(lines)
fs.writeFile(outPath, table.concat(lines, "\n"))
print(#lines, "groups written to", outPath)
