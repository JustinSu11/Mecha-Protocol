-- Lists what a copy of the place holds in the parts that the arena's step changes. It only reads the file.
-- lune run tmp-arena-place/list.luau <place.rbxl>
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local place = roblox.deserializePlace(fs.readFile(process.args[1]))
local yard = place:GetService("Workspace"):FindFirstChild("SoloYard")

local function attributes(item)
	local list = {}
	for name, value in item:GetAttributes() do
		table.insert(list, `{name}={value}`)
	end
	table.sort(list)
	return if #list > 0 then ` [{table.concat(list, ", ")}]` else ""
end

-- The box around the parts of an item, seen from the pivot.
local function box(item)
	local low, high, parts, meshes = nil, nil, 0, 0
	local function add(part)
		if not part:IsA("BasePart") then
			return
		end
		parts += 1
		meshes += if part:IsA("MeshPart") then 1 else 0
		local at, half = part.CFrame.Position, part.Size.Magnitude / 2
		local one = roblox.Vector3.new(1, 1, 1) * half
		low = if low then low:Min(at - one) else at - one
		high = if high then high:Max(at + one) else at + one
	end
	add(item)
	for _, part in item:GetDescendants() do
		add(part)
	end
	if parts == 0 then
		return ""
	end
	local function short(v)
		return `{math.round(v.X)} {math.round(v.Y)} {math.round(v.Z)}`
	end
	return ` parts {parts}, meshes {meshes}, from {short(low)} to {short(high)}`
end

local function show(item, deep, most)
	print(
		`{string.rep("  ", deep)}{item.Name} ({item.ClassName}) {#item:GetDescendants()}{box(item)}{attributes(item)}`
	)
	if deep >= most then
		return
	end
	local children = item:GetChildren()
	table.sort(children, function(a, b)
		return a.Name < b.Name
	end)
	-- Long lists of the same kind of thing: only the first three.
	local seen = {}
	for _, child in children do
		local kind = string.gsub(child.Name, "%d+", "#")
		seen[kind] = (seen[kind] or 0) + 1
		if seen[kind] <= 3 then
			show(child, deep + 1, most)
		end
	end
	for kind, count in seen do
		if count > 3 then
			print(`{string.rep("  ", deep + 1)}... {count} of {kind}`)
		end
	end
end

print("WORKSPACE", attributes(place:GetService("Workspace")))
for _, item in place:GetService("Workspace"):GetChildren() do
	print(` {item.Name} ({item.ClassName}) {#item:GetDescendants()}{box(item)}`)
end
for _, name in { "WorldPivotData", "PrimaryPart", "WorldPivot" } do
	print(
		"YARD",
		name,
		pcall(function()
			return tostring((yard :: any)[name])
		end)
	)
end
show(yard, 0, 1)
print("ARENA")
show(yard.Arena, 0, 2)
print("SPAWNS")
show(yard.SpawnPoints, 0, 3)
print("FOUNDATIONS")
show(yard.Foundations, 0, 2)
local storage = place:GetService("ServerStorage")
print("STORAGE")
show(storage, 0, 2)
print("REPLICATED")
show(place:GetService("ReplicatedStorage"), 0, 1)
print("MATERIALS")
show(place:GetService("MaterialService"), 0, 1)
print("LIGHTING")
show(place:GetService("Lighting"), 0, 1)
