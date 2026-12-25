-- Packs the plugin that puts the new hangar into the game's place. In the folder of the repo:
-- lune run tmp-hangar-place/make.luau <plugin.rbxmx> [trial]
-- It stops if a mesh or picture has no ID in models/assets.json yet. With `trial` it only says which.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local GiantBayKit = require("../.lune/giantBayKit")
local count = require("./count")
local bayPieces = require("../models/map/bay_pieces")
local yardPieces = require("../models/map/yard_pieces")

local dockMeshes =
	luau.load(fs.readFile("models/map/dock_meshes.luau"), { environment = { Vector3 = roblox.Vector3 } })()

local PLACE = 125952188173765
local PICTURES = {
	"BayTrim.Color",
	"BayTrim.Normal",
	"BayTrim.Rough",
	"BayTrim.Metal",
	"BayTrim.Glow",
	"BayFloor.Color",
	"BayFloor.Normal",
	"BayFloor.Rough",
	"BayMarks.Color",
	"BayScreens.Color",
	"BayScreens.Glow",
	"YardGround.Color",
	"YardGround.Normal",
	"YardGround.Rough",
	"YardFar.Color",
}
local out, trial = process.args[1], process.args[2] == "trial"
assert(out, "needed: the new plugin file")

-- The IDs of what the hangar uses.
local known, lines, missing = serde.decode("json", fs.readFile("models/assets.json")), {}, {}
local function need(name: string)
	if known[name] then
		table.insert(lines, string.format("\t[%q] = %d,", name, known[name]))
	else
		table.insert(missing, name)
	end
end
for name, channels in dockMeshes do
	for channel in channels do
		need(`{name}.{channel}`)
	end
end
for _, list in { bayPieces, yardPieces } do
	for name in list.pieces do
		need(name)
	end
end
for _, name in PICTURES do
	need(name)
end
table.sort(lines)
table.sort(missing)
if #missing > 0 then
	print(`{#missing} have no ID yet: {table.concat(missing, " ")}`)
	assert(trial, "the hangar isn't uploaded whole")
end

-- The same build on a stand-in of the place says what has to stand there in the end.
local yard = GiantBayKit.whole(function(place)
	for _, name in { "Perimeter", "Distant foundry", "Elevator" } do
		local model = roblox.Instance.new("Model")
		model.Name = name
		model.Parent = place
	end
end)
local dress = GiantBayKit.dresser("bay_look", bayPieces)
for slot = 1, 32 do
	dress(yard, slot)
end
GiantBayKit.dresser("yard_look", yardPieces)(yard)
local want = {}
for name, number in count(yard, dockMeshes) do
	table.insert(want, string.format("\t[%q] = %d,", name, number))
end
table.sort(want)
print(table.concat(want, "\n"))

local folder = roblox.Instance.new("Folder")
folder.Name = "MechaHangarPlace"
local function add(class: string, name: string, source: string)
	local item = roblox.Instance.new(class)
	item.Name = name
	item.Source = source
	item.Parent = folder
end
local main, replaced =
	string.gsub(fs.readFile("tmp-hangar-place/main.luau"), "local PLACE = 0", `local PLACE = {PLACE}`)
assert(replaced == 1, "main.luau has no PLACE")
add("Script", "Main", main)
add("ModuleScript", "count", fs.readFile("tmp-hangar-place/count.luau"))
add("ModuleScript", "ids", `return \{\n{table.concat(lines, "\n")}\n}`)
add("ModuleScript", "want", `return \{\n{table.concat(want, "\n")}\n}`)
add("ModuleScript", "DockPlan", fs.readFile("src/shared/DockPlan.luau"))
for _, name in
	{
		"giant_plan",
		"giant_ring",
		"giant_bay",
		"giant_yard",
		"giant_outside",
		"dock",
		"dock_meshes",
		"station",
		"look_kit",
		"bay_look",
		"bay_pieces",
		"yard_look",
		"yard_pieces",
	}
do
	add("ModuleScript", name, fs.readFile(`models/map/{name}.luau`))
end
fs.writeFile(out, roblox.serializeModel({ folder }, true))
print(`{#lines} IDs, {#folder:GetChildren()} scripts`)
