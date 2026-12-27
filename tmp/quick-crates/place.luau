-- Builds a local test place: an older saved map with these scripts in it.
-- lune run tmp/quick-crates/place.luau <map.rbxl> <code.rbxl from "rojo build"> <new file.rbxl>
-- Run it in the folder of the repo.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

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

-- Reduced Motion is a setting of the device, so `workspace:SetAttribute("Calm", true)` stands in for it in this copy.
local swapped = 0
for _, thing in at(map, { "StarterPlayer", "StarterPlayerScripts", "Client" }):GetDescendants() do
	if thing:IsA("LuaSourceContainer") and string.find(thing.Source, "GuiService.ReducedMotionEnabled", 1, true) then
		thing.Source =
			string.gsub(thing.Source, "GuiService%.ReducedMotionEnabled", '(workspace:GetAttribute("Calm") == true)')
		swapped += 1
	end
end
print("scripts that listen to Calm:", swapped)

-- Opens crates one after another for a recording.
local player = at(map, { "StarterPlayer", "StarterPlayerScripts" })
local before = player:FindFirstChild("QuickCrates")
if before then
	before:Destroy()
end
local driver = roblox.Instance.new("LocalScript")
driver.Name = "QuickCrates"
driver.Source = fs.readFile("tmp/quick-crates/driver.client.luau")
driver.Parent = player
local cases = at(map, { "ReplicatedStorage", "CrateCases" })
local parts = at(map, { "ReplicatedStorage", "PartModels" })
print(
	"crate models:",
	if cases then #cases:GetChildren() else "none",
	"part models:",
	if parts then #parts:GetChildren() else "none"
)
for _, id in { "JunkCannon", "MilitaryCannon", "ColossusBlade", "ColossusCannon", "ForbiddenRailgun" } do
	print(id, parts and parts:FindFirstChild(id) ~= nil, parts and parts:FindFirstChild(id .. "Full") ~= nil)
end
fs.writeFile(outPath, roblox.serializePlace(map))
print("wrote", outPath)
