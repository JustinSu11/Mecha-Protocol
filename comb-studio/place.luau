-- Builds a local test place: a copy of the map with the scripts of this branch in it, plus the test of the shields.
-- lune run comb-studio/place.luau <map.rbxl> <code.rbxl from "rojo build"> <new file.rbxl>
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local patches = require("./patches")

local mapPath, codePath, outPath = process.args[1], process.args[2], process.args[3]
assert(mapPath and codePath and outPath, "three paths needed: map, code, new file")
assert(not fs.isFile(outPath), "the new file already exists: " .. outPath)
local map = roblox.deserializePlace(fs.readFile(mapPath))
local code = roblox.deserializePlace(fs.readFile(codePath))
for _, path in
	{
		{ "ReplicatedStorage", "Shared" },
		{ "ServerScriptService", "Server" },
		{ "StarterPlayer", "StarterPlayerScripts", "Client" },
	}
do
	local new = patches.at(code, path)
	local parent = patches.at(map, { table.unpack(path, 1, #path - 1) })
	local old = parent:FindFirstChild(path[#path])
	if old then
		old:Destroy()
	end
	local copy = new:Clone()
	copy.Parent = parent
	assert(#copy:GetDescendants() == #new:GetDescendants(), table.concat(path, ".") .. " was not copied whole")
end
for _, thing in map:GetService("ServerScriptService"):GetChildren() do
	if thing.Name ~= "Server" then
		print("leftover in ServerScriptService, taken out:", thing.Name)
		thing:Destroy()
	end
end
for _, thing in patches.at(map, { "StarterPlayer", "StarterPlayerScripts" }):GetChildren() do
	if thing.Name ~= "Client" then
		print("leftover in StarterPlayerScripts, taken out:", thing.Name)
		thing:Destroy()
	end
end
local images = patches.at(map, { "ReplicatedStorage", "Shared", "FxImages" })
-- Until the two new pictures are uploaded, this copy reads them from a folder of Studio.
for _, name in { "HexShard", "Hexagon" } do
	if not images.Source:find(`{name} = `, 1, true) then
		local line = `\t{name} = "rbxasset://textures/mecha-comb-test/{name}.png",\n`
		patches.patch(images, "\tJet1 = ", line .. "\tJet1 = ")
		print("from the Studio folder:", name)
	end
end
local _, ids = images.Source:gsub("rbxasset", "")
assert(ids == 19, `19 pictures expected, FxImages has {ids}`)

-- The test stops the clock of the honeycombs, keeps particles for longer, and can pretend to be a phone.
local client = patches.at(map, { "StarterPlayer", "StarterPlayerScripts", "Client" })
local combs, bursts = client:FindFirstChild("Honeycombs"), client:FindFirstChild("Bursts")
local clocks
combs.Source, clocks = combs.Source:gsub("os%.clock%(%)", "(_G.CombAt or os.clock())")
assert(clocks == 4, `Honeycombs reads the clock {clocks} times`)
local phone = "UserInputService.PreferredInput == Enum.PreferredInput.Touch"
for _, script in { combs, bursts } do
	patches.patch(script, phone, `(workspace:GetAttribute("CombPhone") == true or {phone})`)
end
patches.patch(
	bursts,
	"task.delay(Vfx.length(effect), function()",
	"task.delay(Vfx.length(effect) + (_G.CombHold or 0), function()"
)
patches.patch(
	bursts,
	"task.delay(busyFor(effect), giveBack",
	"task.delay(busyFor(effect) + (_G.CombHold or 0), giveBack"
)
patches.shields(map)
patches.add("Script", "CombStage", "CombStage.server.luau", map:GetService("ServerScriptService"))
patches.add(
	"LocalScript",
	"CombTest",
	"CombTest.client.luau",
	patches.at(map, { "StarterPlayer", "StarterPlayerScripts" })
)
local world = map:GetService("Workspace")
for _, name in { "BalanceTest", "BotWatch" } do
	world:SetAttribute(name, nil)
end
world:SetAttribute("MechTest", 0)
world:SetAttribute("BotTest", 8)
fs.writeFile(outPath, roblox.serializePlace(map))
print("wrote", outPath)
