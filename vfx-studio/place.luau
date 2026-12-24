-- Builds a local test place: an older saved map with the scripts of this branch in it, plus the effects test.
-- lune run vfx-studio/place.luau <map.rbxl> <code.rbxl from "rojo build"> <new file.rbxl> [<code of dev.rbxl>]
-- With the code of dev, it gets the old effects too, to compare what they cost, and 32 mechs that walk instead of bots.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local mapPath, codePath, outPath = process.args[1], process.args[2], process.args[3]
assert(mapPath and codePath and outPath, "three paths needed: map, code, new file")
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
-- Until the pictures are uploaded, this copy reads them from a folder of Studio.
local lines = { "local FxImages: { [string]: string } = {" }
for _, file in fs.readDir("effects") do
	local picture = file:match("^(%w+)%.png$")
	if picture then
		table.insert(lines, `\t{picture} = "rbxasset://textures/mecha-vfx-test/{file}",`)
	end
end
table.insert(lines, "}\nreturn FxImages\n")
assert(#lines == 19, "17 pictures expected")
local images = assert(at(map, { "ReplicatedStorage", "Shared", "FxImages" }), "FxImages is missing")
local _, ids = images.Source:gsub("rbxassetid://%d+", "")
assert(ids == 0 or ids == 17, "FxImages has only some of the ids")
if ids == 0 then
	images.Source = table.concat(lines, "\n")
end
print("pictures:", if ids == 17 then "uploaded" else "from the Studio folder")
local test = roblox.Instance.new("LocalScript")
test.Name = "VfxTest"
test.Source = fs.readFile("vfx-studio/VfxTest.client.luau")
test.Parent = at(map, { "StarterPlayer", "StarterPlayerScripts" })
local world = map:GetService("Workspace")
local devPath = process.args[4]
world:SetAttribute("MechTest", if devPath then 32 else 0)
world:SetAttribute("BotTest", if devPath then 0 else 6)
if devPath then
	local dev = roblox.deserializePlace(fs.readFile(devPath))
	local shared = assert(at(dev, { "ReplicatedStorage", "Shared" })):Clone()
	shared.Name = "SharedOld"
	shared.Parent = map:GetService("ReplicatedStorage")
	local client = roblox.Instance.new("Folder")
	client.Name = "ClientOld"
	for _, name in { "Bursts", "Round", "Tracers" } do
		local module = assert(at(dev, { "StarterPlayer", "StarterPlayerScripts", "Client", name })):Clone()
		module.Source = module.Source:gsub('"Shared"', '"SharedOld"')
		module.Parent = client
	end
	client.Parent = at(map, { "StarterPlayer", "StarterPlayerScripts" })
end
fs.writeFile(outPath, roblox.serializePlace(map))
print("wrote", outPath)
