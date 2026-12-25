-- Builds a local test place for the look of the new hangar and its yard. Run it in the folder of the repo:
-- lune run tmp/hangar-play/place.luau <map.rbxl> <code.rbxl from "rojo build"> <new file.rbxl> [MechaBay2.rbxmx]
-- With the package of the upload as the fourth, whatever isn't uploaded yet gets made in memory in Studio.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")

local mapPath, codePath, outPath, packPath = table.unpack(process.args)
assert(mapPath and codePath and outPath, "needed: map, code and new file")
assert(not fs.isFile(outPath), "the new file already exists: " .. outPath)
local map = roblox.deserializePlace(fs.readFile(mapPath))
local code = roblox.deserializePlace(fs.readFile(codePath))

local function at(place, path: { string })
	local spot = place:GetService(path[1])
	for index = 2, #path do
		spot = spot and spot:FindFirstChild(path[index])
	end
	return spot
end
for _, path in
	{
		{ "ReplicatedStorage", "Shared" },
		{ "ServerScriptService", "Server" },
		{ "StarterPlayer", "StarterPlayerScripts", "Client" },
	}
do
	local name = table.concat(path, ".")
	local new = assert(at(code, path), name .. " is missing in the code file")
	local old = at(map, path)
	if old then
		old:Destroy()
	end
	local copy = new:Clone()
	copy.Parent = assert(at(map, { table.unpack(path, 1, #path - 1) }), name .. " has no parent in the map")
	assert(#copy:GetDescendants() == #new:GetDescendants(), name .. " was not copied whole")
end

local function add(class: string, name: string, source: string, parent)
	local made = roblox.Instance.new(class)
	made.Name = name
	made.Source = source
	made.Parent = parent
end
local HERE = "tmp/hangar-play/"
local trial = roblox.Instance.new("Folder")
trial.Name = "HangarPlay"
trial.Parent = map:GetService("ReplicatedStorage")
add("ModuleScript", "builds", fs.readFile(HERE .. "builds.luau"), trial)
for _, name in { "setup", "views", "make", "edit", "tune", "far3" } do
	add("ModuleScript", name, fs.readFile(HERE .. name .. ".luau"), trial)
end
add("Script", "HangarPlay", fs.readFile(HERE .. "server.luau"), map:GetService("ServerScriptService"))
add(
	"LocalScript",
	"HangarPlay",
	fs.readFile(HERE .. "client.luau"),
	at(map, { "StarterPlayer", "StarterPlayerScripts" })
)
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
	add("ModuleScript", name, fs.readFile("models/map/" .. name .. ".luau"), trial)
end
-- What is uploaded, by name.
local lines = { "return {" }
for name, id in serde.decode("json", fs.readFile("models/assets.json")) do
	table.insert(lines, string.format("\t[%q] = %d,", name, id))
end
table.insert(lines, "}")
add("ModuleScript", "ids", table.concat(lines, "\n"), trial)
if packPath then
	local missing = roblox.Instance.new("Folder")
	missing.Name = "Missing"
	missing.Parent = trial
	local LONG = 190000 -- Roblox allows 200,000 letters in one value.
	local function keep(name: string, texts: { string })
		local folder = roblox.Instance.new("Folder")
		folder.Name = name
		folder.Parent = missing
		for index, text in texts do
			local value = roblox.Instance.new("StringValue")
			value.Name = tostring(index)
			value.Value = text
			value.Parent = folder
		end
	end
	-- The plugin holds the list as "0" and the meshes from "1" on, each as a script that returns a long text.
	local pack = roblox.deserializeModel(fs.readFile(packPath))[1]
	local texts = {}
	for _, item in pack:GetChildren() do
		local index = tonumber(item.Name)
		if index then
			texts[index] = assert(string.match(item.Source, "^return %[==%[(.*)%]==%]$"), "unknown package")
		end
	end
	local list = texts[0]
	texts[0] = nil
	keep("list", { list })
	keep("meshes", texts)
	for _, name in { "yard_color", "yard_normal", "yard_rough" } do
		local text, pieces = fs.readFile(HERE .. "pictures/" .. name .. ".txt"), {}
		for from = 1, #text, LONG do
			table.insert(pieces, string.sub(text, from, from + LONG - 1))
		end
		keep(name, pieces)
	end
	print("the package has", #serde.decode("json", list), "meshes in", #texts, "texts")
end
fs.writeFile(outPath, roblox.serializePlace(map))
print("wrote", outPath, #lines - 2, "uploads")
