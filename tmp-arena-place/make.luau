-- Packs the plugin that puts the new arena into the game's place. In the folder of the repo:
-- lune run tmp-arena-place/make.luau <folder with Map and all Data files> <plugin.rbxmx> [ids.json]
-- The folder comes from models/map/arena_export.py. Without ids.json it takes the IDs from models/assets.json. It stops if one of the
-- meshes and pictures has none.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")

local PLACE = 125952188173765
local land, out, idFile = process.args[1], process.args[2], process.args[3] or "models/assets.json"
assert(land and out, "needed: the folder with the ground, and the new plugin file")

local folder = roblox.Instance.new("Folder")
folder.Name = "MechaArenaPlace"
local function add(class: string, name: string, parent)
	local item = roblox.Instance.new(class)
	item.Name = name
	item.Parent = parent
	return item
end
local function module(name: string, source: string)
	add("ModuleScript", name, folder).Source = source
end

local known = serde.decode("json", fs.readFile(idFile))
local sizes = serde.decode("json", fs.readFile("tmp-arena-place/sizes.json"))
local text = fs.readFile("tmp-arena-place/list.json")
local list = serde.decode("json", text)
local names, missing, taken = {}, {}, {}
for _, model in list.models do
	for _, mesh in model.meshes do
		table.insert(names, mesh.name)
	end
end
for _, far in list.far do
	table.insert(names, far.name)
end
local meshes = #names
for _, name in names do
	assert(sizes[name], `sizes.json doesn't know {name}`)
end
local pictures = {}
for _, far in list.far do
	pictures[far.picture] = true
end
for _, name in
	{
		"WreckColor",
		"WreckNormal",
		"WreckRough",
		"WreckMetal",
		"StadiumCrowd",
		"LiftPlate",
		"LiftSand1",
		"LiftSand2",
		"WreckCars",
		"WreckCarsNormal",
	}
do
	pictures[name] = true
end
for index = 1, 4 do
	pictures[`StadiumScreen{index}`] = true
end
for name in pictures do
	table.insert(names, name)
end
print(`{meshes} meshes and {#names - meshes} pictures`)
table.sort(names)
local ids = {}
for _, name in names do
	local id = known[name]
	if not id then
		table.insert(missing, name)
		continue
	end
	assert(not taken[id], `{name} and {taken[id]} have the same ID`)
	taken[id] = name
	table.insert(ids, string.format("\t[%q] = %d,", name, id))
end
assert(#missing == 0, `{#missing} have no ID yet: {table.concat(missing, " ")}`)
local want = {}
for name, size in sizes do
	table.insert(want, string.format("\t[%q] = { %s },", name, table.concat(size, ", ")))
end
table.sort(want)

local main, replaced = string.gsub(fs.readFile("tmp-arena-place/main.luau"), "local PLACE = 0", `local PLACE = {PLACE}`)
assert(replaced == 1, "main.luau has no PLACE")
add("Script", "Main", folder).Source = main
module("ids", `return \{\n{table.concat(ids, "\n")}\n}`)
module("sizes", `return \{\n{table.concat(want, "\n")}\n}`)
for _, name in { "arena_ground", "wrecks", "wreck_assets", "lift_plates" } do
	module(name, fs.readFile(`models/map/{name}.luau`))
end
for _, file in fs.readDir(land) do
	module((file:gsub("%.luau$", "")), fs.readFile(`{land}/{file}`))
end
-- Roblox allows 200,000 letters in one value.
local LONG = 190000
local pack = add("Folder", "list", folder)
for index = 1, math.ceil(#text / LONG) do
	add("StringValue", tostring(index), pack).Value = string.sub(text, (index - 1) * LONG + 1, index * LONG)
end
fs.writeFile(out, roblox.serializeModel({ folder }, true))
print(`{meshes} meshes, {#names - meshes} pictures, {#folder:GetChildren()} scripts and lists`)
