-- Builds a local test place: a saved map with other scripts in it and the test.
-- lune run place.luau <map.rbxl> <code.rbxl from "rojo build"> <folder of this script> <new file.rbxl>
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local mapPath, codePath, here, outPath = table.unpack(process.args)
assert(mapPath and codePath and here and outPath, "four paths needed: map, code, folder of the test, new file")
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
	local parent = assert(at(map, { table.unpack(path, 1, #path - 1) }), name .. " has no parent in the map")
	local copy = new:Clone()
	copy.Parent = parent
	assert(#copy:GetDescendants() == #new:GetDescendants(), name .. " was not copied whole")
	print("swapped", name, #copy:GetDescendants() + 1)
end
local test = roblox.Instance.new("Script")
test.Name = "DockStuckTest"
test.Source = fs.readFile(here .. "/server.luau")
local builds = roblox.Instance.new("ModuleScript")
builds.Name = "Builds"
builds.Source = fs.readFile(here .. "/builds.luau")
builds.Parent = test
test.Parent = map:GetService("ServerScriptService")
local ring = map:GetService("Workspace"):FindFirstChild("SoloYard"):FindFirstChild("HangarRing")
-- Dock02 becomes a second new dock: the player gets one, and the test drives in the other.
local docks = ring:FindFirstChild("Docks")
local first, second = docks:FindFirstChild("Dock01"), docks:FindFirstChild("Dock02")
assert(first and first:FindFirstChild("BridgeLeft"), "Dock01 of this map isn't a new dock")
if not second:FindFirstChild("BridgeLeft") then
	local from, to = first:FindFirstChild("MechSpot").CFrame, second:FindFirstChild("MechSpot").CFrame
	local copy = first:Clone()
	copy.Name = "Dock02"
	for _, item in copy:GetDescendants() do
		if item:IsA("BasePart") then
			item.CFrame = to * from:Inverse() * item.CFrame
		end
	end
	second:Destroy()
	copy.Parent = docks
end
local fresh = 0
for _, dock in ring:FindFirstChild("Docks"):GetChildren() do
	fresh += if dock:FindFirstChild("BridgeLeft") then 1 else 0
end
print("new docks in this map:", fresh)
fs.writeFile(outPath, roblox.serializePlace(map))
print("wrote", outPath)
