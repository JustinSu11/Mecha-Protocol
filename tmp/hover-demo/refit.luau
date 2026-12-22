-- Puts new code into a local demo place that already has the models and pilots: the look and part models of a saved map, this branch's code, and the demo's stage.
-- lune run place.luau <map.rbxl> <code.rbxl from "rojo build"> <this folder> <new file.rbxl>
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local Instance = roblox.Instance

local mapPath, codePath, folder, outPath = table.unpack(process.args)
assert(mapPath and codePath and folder and outPath, "four paths needed: map, code, this folder, new file")
assert(not fs.isFile(outPath), `the new file already exists: {outPath}`)
local place = roblox.deserializePlace(fs.readFile(mapPath))
local code = roblox.deserializePlace(fs.readFile(codePath))
local function read(name: string): string
	return fs.readFile(`{folder}/{name}`)
end
local function script(class: string, name: string, source: string, parent)
	local made = Instance.new(class)
	made.Name = name
	made.Source = source
	made.Parent = parent
	return made
end
local function swapped(text: string, from: string, to: string): string
	local at, last = string.find(text, from, 1, true)
	assert(at and last, `not found: {from}`)
	return string.sub(text, 1, at - 1) .. to .. string.sub(text, last + 1)
end

-- Nothing of the arena or the hangar is needed, only its light and its part models.
local world = place:GetService("Workspace")
for _, item in world:GetChildren() do
	if item.ClassName ~= "Terrain" and item.ClassName ~= "Camera" then
		item:Destroy()
	end
end
world.StreamingEnabled = false
for _, name in { "ServerScriptService", "StarterGui", "StarterPack" } do
	place:GetService(name):ClearAllChildren()
end
local storage, server = place:GetService("ReplicatedStorage"), place:GetService("ServerStorage")
local starter = place:GetService("StarterPlayer")
for _, holder in starter:GetChildren() do
	holder:ClearAllChildren()
end
local scripts = starter:FindFirstChild("StarterPlayerScripts")
local old = storage:FindFirstChild("Shared")
if old then
	old:Destroy()
end
code:GetService("ReplicatedStorage"):FindFirstChild("Shared"):Clone().Parent = storage
local serverCode = code:GetService("ServerScriptService"):FindFirstChild("Server"):Clone()
serverCode.Parent = place:GetService("ServerScriptService")
local client = code:GetService("StarterPlayer"):FindFirstChild("StarterPlayerScripts"):FindFirstChild("Client"):Clone()
client.Parent = scripts
-- The game itself doesn't run. The demo starts the pieces it shows.
serverCode:FindFirstChild("Main"):Destroy()
client:FindFirstChild("Main"):Destroy()

-- Mechs marked `FlatFeet` walk with the game's code as it is on dev, and all others with this branch's.
local nearby = client:FindFirstChild("Nearby")
local original = nearby.Source
local LINE = 'local root = mech:IsA("Model") and mech.PrimaryPart'
nearby.Source =
	swapped(original, LINE, 'local root = mech:IsA("Model") and not mech:GetAttribute("FlatFeet") and mech.PrimaryPart')
script(
	"ModuleScript",
	"NearbyOld",
	swapped(original, LINE, 'local root = mech:IsA("Model") and mech:GetAttribute("FlatFeet") and mech.PrimaryPart'),
	client
)
-- Both add up how long they take, for the scene with 32 mechs.
local RUN = "	Nearby.animate(animate)\n"
local TIMED = [[
	Nearby.animate(function(mech, root, seconds)
		local began = os.clock()
		animate(mech, root, seconds)
		_G.DemoWalk = (_G.DemoWalk or 0) + os.clock() - began
	end)
]]
local walk = client:FindFirstChild("Walk")
walk.Source = swapped(walk.Source, RUN, TIMED)
local suspension = client:FindFirstChild("Suspension")
local HOLD = "	local size = block.Size\n"
suspension.Source = swapped(suspension.Source, HOLD, '	if workspace:GetAttribute("NoStruts") then return end\n' .. HOLD)
local hoverDust = client:FindFirstChild("HoverDust")
local DUE = "PUFFS[detail] * seconds"
hoverDust.Source = swapped(hoverDust.Source, DUE, 'PUFFS[detail] * (workspace:GetAttribute("DemoDust") or 1) * seconds')
hoverDust.Source = swapped(
	hoverDust.Source,
	"	Nearby.animate(function(mech, root, seconds)\n",
	[[
	local function timed(run)
		Nearby.animate(function(mech, root, seconds)
			local began = os.clock()
			run(mech, root, seconds)
			_G.DemoDust = (_G.DemoDust or 0) + os.clock() - began
		end)
	end
	timed(function(mech, root, seconds)
]]
)
script("ModuleScript", "DemoStage", read("stage.luau"), storage)
script("Script", "DemoServer", read("server.luau"), place:GetService("ServerScriptService"))
script("LocalScript", "DemoClient", read("client.luau"), scripts)
local models = storage:FindFirstChild("PartModels")
print("part models in the map:", if models then #models:GetChildren() else 0)
for _, name in
	{
		"JunkWheel",
		"JunkHoverPad",
		"JunkScattergun",
		"JunkSeeker",
		"JunkMachineGun",
		"JunkCube",
		"JunkFrame",
	}
do
	print(name, if models and models:FindFirstChild(name) then "has a model" else "NO MODEL")
end
fs.writeFile(outPath, roblox.serializePlace(place))
print("wrote", outPath)
