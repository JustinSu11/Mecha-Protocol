-- Builds a local test place: an older saved map with these scripts in it.
-- lune run tmp/everything-round/place.luau <map.rbxl> <code.rbxl from "rojo build"> <new file.rbxl>
-- Run it in the folder of the repo.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")

local mapPath, codePath, outPath = table.unpack(process.args)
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
		{ "ReplicatedFirst", "Join" },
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
-- Whatever an earlier test left in the map.
for _, thing in map:GetService("ServerScriptService"):GetChildren() do
	if thing.Name ~= "Server" then
		print("leftover in ServerScriptService, taken out:", thing.Name)
		thing:Destroy()
	end
end

-- Changes one line of a script in the test place.
local function patch(item, from: string, to: string)
	local source = item.Source
	local first, last = string.find(source, from, 1, true)
	assert(first and not string.find(source, from, last + 1, true), `{item.Name} doesn't have this once: {from}`)
	item.Source = string.sub(source, 1, first - 1) .. to .. string.sub(source, last + 1)
end
-- A shorter fight, to see the arena close.
patch(
	at(map, { "ServerScriptService", "Server", "MatchClock" }),
	"state.timeLeft = LENGTHS[phase]",
	'state.timeLeft = if phase == "Fight" then workspace:GetAttribute("FightSeconds") or LENGTHS[phase] else LENGTHS[phase]'
)
-- Whether the bots go easy (as in the game unless this copy says so), and whether all of them drive a melee mech, as this copy's Workspace says.
patch(
	at(map, { "ServerScriptService", "Server", "BotPlan" }),
	"function BotPlan.isEasy(fought: { number }): boolean",
	'function BotPlan.isEasy(fought: { number }): boolean\n\tlocal easy = workspace:GetAttribute("EasyBots")\n\tif easy ~= nil then return easy == true end'
)
patch(
	at(map, { "ServerScriptService", "Server", "BotSquads" }),
	"squad.isStrong = squad.isStrong or pick",
	'if workspace:GetAttribute("StrongBots") == true then pick = random:NextInteger(#BotBuilds.list + 1, #builds) end\n\t\tsquad.isStrong = squad.isStrong or pick'
)
-- No bot carries a shield. With the attribute AllShields on the Workspace, set before Play, every mech in this copy has one.
patch(
	at(map, { "ReplicatedStorage", "Shared", "Damage" }),
	"local strongest = 0",
	'local strongest = if workspace:GetAttribute("AllShields") == true then 1200 else 0'
)
-- The pilot's four new sounds have no files yet. In this copy they borrow others, so that they can be counted.
local files = at(map, { "ReplicatedStorage", "Shared", "SoundFiles" })
patch(files, "Spotted = { { 0,", "Spotted = { { 85728580108576,")
patch(files, "EnergyEmpty = { { 0,", "EnergyEmpty = { { 79338500359059,")
patch(files, "BoostEmpty = { { 0,", "BoostEmpty = { { 79338500359059,")
patch(files, "AbilityReady = { { 0,", "AbilityReady = { { 85728580108576,")

local builds = require("./builds")
local function add(class: string, name: string, file: string, parent)
	local made = roblox.Instance.new(class)
	made.Name = name
	made.Source = fs.readFile("tmp/everything-round/" .. file)
	made.Parent = parent
	return made
end
local test = add("Script", "HealWatch", "heal.server.luau", map:GetService("ServerScriptService"))
local list = roblox.Instance.new("StringValue")
list.Name = "Builds"
list.Value = serde.encode("json", builds)
list.Parent = test
local give = add("Script", "GiveWatch", "give.server.luau", map:GetService("ServerScriptService"))
list:Clone().Parent = give
add("Script", "PaceWatch", "pace.server.luau", map:GetService("ServerScriptService"))
add("Script", "StormWatch", "storm.server.luau", map:GetService("ServerScriptService"))
add("Script", "ShieldWatch", "shields.server.luau", map:GetService("ServerScriptService"))
add("Script", "StepWatch", "steps.server.luau", map:GetService("ServerScriptService"))
local player = at(map, { "StarterPlayer", "StarterPlayerScripts" })
for name, file in { SoundWatch = "sounds.client.luau", FrameWatch = "frames.client.luau" } do
	local before = player:FindFirstChild(name)
	if before then
		before:Destroy()
	end
	add("LocalScript", name, file, player)
end
local world = map:GetService("Workspace")
for _, name in { "BalanceTest", "MechTest", "BotTest", "BotWatch", "AllShields", "BreakShields" } do
	world:SetAttribute(name, nil)
end
fs.writeFile(outPath, roblox.serializePlace(map))
print("wrote", outPath)
