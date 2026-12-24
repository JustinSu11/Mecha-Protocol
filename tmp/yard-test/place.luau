-- Builds a local test place for the hangar with its yard.
-- lune run tmp/yard-test/place.luau <map.rbxl> <code.rbxl from "rojo build"> <new file.rbxl>
-- Run it in the folder of the repo.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")

local mapPath, codePath, outPath = table.unpack(process.args)
assert(outPath, "needed: map, code and new file")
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

-- Changes one line of a script in the test place.
local function patch(item, from: string, to: string)
	local source = item.Source
	local first, last = string.find(source, from, 1, true)
	assert(first and not string.find(source, from, last + 1, true), `{item.Name} doesn't have this once: {from}`)
	item.Source = string.sub(source, 1, first - 1) .. to .. string.sub(source, last + 1)
end
-- The ride up can be slowed down for pictures.
local launch = at(map, { "ServerScriptService", "Server", "ArenaLaunch" })
patch(launch, "travel(trips, RISE, function", 'travel(trips, workspace:GetAttribute("SlowRise") or RISE, function')

-- A shorter fight, to see the arena close.
patch(
	at(map, { "ServerScriptService", "Server", "MatchClock" }),
	"state.timeLeft = LENGTHS[phase]",
	'state.timeLeft = if phase == "Fight" then workspace:GetAttribute("FightSeconds") or LENGTHS[phase] else LENGTHS[phase]'
)

local function add(class: string, name: string, source: string?, parent)
	local made = roblox.Instance.new(class)
	made.Name = name
	if source then
		made.Source = source
	end
	made.Parent = parent
	return made
end
local HERE = "tmp/yard-test/"
local trial = add("Folder", "YardTrial", nil, map:GetService("ReplicatedStorage"))
add("ModuleScript", "builds", fs.readFile(HERE .. "builds.luau"), trial)
add("ModuleScript", "setup", fs.readFile(HERE .. "setup.luau"), trial)
add("Script", "YardTest", fs.readFile(HERE .. "server.luau"), map:GetService("ServerScriptService"))
add("LocalScript", "YardTest", fs.readFile(HERE .. "client.luau"), at(map, { "StarterPlayer", "StarterPlayerScripts" }))
add("Script", "YardSpeed", fs.readFile(HERE .. "speed_server.luau"), map:GetService("ServerScriptService"))
add(
	"LocalScript",
	"YardSpeed",
	fs.readFile(HERE .. "speed_client.luau"),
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
fs.writeFile(outPath, roblox.serializePlace(map))
print("wrote", outPath)
