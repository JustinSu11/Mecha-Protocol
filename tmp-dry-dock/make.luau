-- Packs the plugin that turns a copy of the version's file into Dry Dock's place. In the folder of the repo, after make.py:
-- lune run tmp-dry-dock/make.luau <plugin.rbxmx> [ids.json]
-- Without ids.json it takes the IDs from models/assets.json. It stops if one of the meshes and pictures has none.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")

local out, idFile = process.args[1], process.args[2] or "models/assets.json"
assert(out, "needed: the new plugin file")
local HERE, MAP = "tmp-dry-dock", "dry_dock"

local folder = roblox.Instance.new("Folder")
folder.Name = "MechaDryDock"
local function add(class: string, name: string, parent)
	local item = roblox.Instance.new(class)
	item.Name = name
	item.Parent = parent
	return item
end
local function long(name: string, text: string)
	-- Roblox allows 200,000 letters in one value.
	local LONG, pack = 190000, add("Folder", name, folder)
	for index = 1, math.ceil(#text / LONG) do
		add("StringValue", tostring(index), pack).Value = string.sub(text, (index - 1) * LONG + 1, index * LONG)
	end
end

local known = serde.decode("json", fs.readFile(idFile))
local text, rocks = fs.readFile(`{HERE}/list.json`), fs.readFile(`{HERE}/rocks.json`)
local list = serde.decode("json", text)
local sizes = serde.decode("json", fs.readFile(`{HERE}/sizes.json`))
local listed, meshes, pictures = {}, {}, {}
for _, model in list.models do
	for _, mesh in model.meshes do
		-- As in wreck_assets.luau: the map's own shape comes first.
		local own = `{MAP}.{mesh.name}`
		listed[mesh.name] = true
		meshes[if known[own] or sizes[own] then own else mesh.name] = true
	end
end
for _, far in list.far do
	meshes[`{MAP}.{far.name}`], pictures[`{MAP}.{far.picture}`] = true, true
end
for name, rock in serde.decode("json", rocks).models do
	for _, piece in rock.pieces do
		assert(not listed[string.gsub(piece.name, `^{MAP}%.`, "")], `{piece.name} would take the place of a mesh of the list`)
		meshes[piece.name] = true
	end
	pictures[`{MAP}.{name}Color`], pictures[`{MAP}.{name}Normal`] = true, true
end
for tile in string.gmatch(fs.readFile(`{HERE}/land/Map.luau`), 'tile = "([^"]+)"') do
	pictures[`{tile}Color`], pictures[`{tile}Normal`] = true, true
end
for _, name in { "Color", "Normal", "Rough", "Metal", "Cars", "CarsNormal" } do
	pictures[`Wreck{name}`] = true
end
for _, name in { "StadiumCrowd", "StadiumCrowd2", "LiftPlate", "LiftSand1", "LiftSand2" } do
	pictures[name] = true
end
for index = 1, 4 do
	pictures[`StadiumScreen{index}`] = true
end
local ids, missing, taken, shown, count = {}, {}, {}, {}, { 0, 0 }
for index, all in { meshes, pictures } do
	for name in all do
		count[index] += 1
		local id = known[name]
		if not id then
			table.insert(missing, name)
			continue
		end
		assert(not taken[id], `{name} and {taken[id]} have the same ID`)
		ids[name], taken[id] = id, name
		if index == 2 then
			table.insert(shown, name)
		end
	end
end
table.sort(missing)
assert(#missing == 0, `{#missing} have no ID yet: {table.concat(missing, " ")}`)

add("Script", "Main", folder).Source = fs.readFile(`{HERE}/main.luau`)
for _, name in { "arena_ground", "wrecks", "wreck_assets", "lift_plates", "arenas/dry_dock_horizon" } do
	add("ModuleScript", string.match(name, "[^/]+$"), folder).Source = fs.readFile(`models/map/{name}.luau`)
end
for _, file in fs.readDir(`{HERE}/land`) do
	add("ModuleScript", (string.gsub(file, "%.luau$", "")), folder).Source = fs.readFile(`{HERE}/land/{file}`)
end
add("ModuleScript", "views", folder).Source = fs.readFile(`{HERE}/views.luau`)
add("ModuleScript", "Skies", folder).Source = fs.readFile("src/shared/Skies.luau")
long("list", text)
long("rocks", rocks)
long("sizes", fs.readFile(`{HERE}/sizes.json`))
long("roll", fs.readFile(`{HERE}/roll.json`))
long("ids", serde.encode("json", ids))
long("pictures", serde.encode("json", shown))
fs.writeFile(out, roblox.serializeModel({ folder }, true))
print(`{count[1]} meshes, {count[2]} pictures`)
