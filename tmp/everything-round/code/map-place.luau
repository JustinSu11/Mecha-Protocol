-- Makes the real place file of an arena map: a local copy of the map with the scripts of the version in it, and nothing else that a
-- test left behind. Justin publishes it as a place of its own. Never for the shared place.
-- lune run tmp/everything-round/code/map-place.luau <map.rbxl> <code.rbxl from "rojo build"> <new file.rbxl> hangar|map
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local mapPath, codePath, outPath, kind = table.unpack(process.args)
assert(outPath and (kind == "hangar" or kind == "map"), "needed: map, code, new file, and hangar or map")
assert(not fs.isFile(outPath), "the new file already exists: " .. outPath)
local map = roblox.deserializePlace(fs.readFile(mapPath))
local code = roblox.deserializePlace(fs.readFile(codePath))
local problems: { string } = {}

-- The scripts. Everything of an earlier test beside them goes.
for _, path in
	{
		{ "ReplicatedFirst", "Join" },
		{ "ReplicatedStorage", "Shared" },
		{ "ServerScriptService", "Server" },
		{ "StarterPlayer", "StarterPlayerScripts", "Client" },
	}
do
	local from, to = code:GetService(path[1]), map:GetService(path[1])
	for index = 2, #path - 1 do
		from = assert(from:FindFirstChild(path[index]), "the code has no " .. path[index])
		local inside = to:FindFirstChild(path[index])
		if not inside then
			inside = roblox.Instance.new(path[index])
			inside.Parent = to
		end
		to = inside
	end
	local name = path[#path]
	local new = assert(from:FindFirstChild(name), "the code has no " .. name)
	for _, old in to:GetChildren() do
		if old.Name == name then
			old:Destroy()
		elseif old:IsA("LuaSourceContainer") or #old:GetDescendants() > 0 then
			if path[1] ~= "ReplicatedStorage" then
				print("taken out:", path[1], old.Name)
				old:Destroy()
			else
				print("left in ReplicatedStorage:", old.Name)
			end
		end
	end
	local copy = new:Clone()
	copy.Parent = to
	assert(#copy:GetDescendants() == #new:GetDescendants(), name .. " was not copied whole")
end
for _, name in { "ArenaPlay", "NewArena" } do
	for _, service in { "ReplicatedStorage", "ServerStorage" } do
		local old = map:GetService(service):FindFirstChild(name)
		if old then
			print("taken out:", service, name)
			old:Destroy()
		end
	end
end

-- What no code uses only makes the servers of this map start later: the old map copies, the old models and an old dock test. They stay
-- in the shared place and its versions.
local USED = { LevelKits = true, MapPieces = true, PilotLooks = true, ScrapyardKit = true }
local store = map:GetService("ServerStorage")
local inStore = #store:GetDescendants()
for _, item in store:GetChildren() do
	if not USED[item.Name] then
		print("taken out of ServerStorage:", item.Name, #item:GetDescendants())
		item:Destroy()
	end
end
print("ServerStorage:", inStore, "before,", #store:GetDescendants(), "now")
for _, left in store:GetChildren() do
	print("  has", left.Name, #left:GetDescendants())
end

-- No switch of a test stays on. The tester kit would give parts away on both sides of a move, so nothing would be measured.
local world = map:GetService("Workspace")
for name in world:GetAttributes() do
	if name ~= "Level" then
		print("attribute off:", name, world:GetAttribute(name))
		world:SetAttribute(name, nil)
	end
end
-- The real place of Dry Dock: no attribute stays, so it behaves like the hangar place.

-- What the game needs to run here.
local yard = world:FindFirstChild("SoloYard")
local kit = map:GetService("ServerStorage"):FindFirstChild("ScrapyardKit")
for name, thing in
	{
		SoloYard = yard or false,
		Arena = yard and yard:FindFirstChild("Arena") or false,
		ScrapyardKit = kit or false,
		PartModels = map:GetService("ReplicatedStorage"):FindFirstChild("PartModels") or false,
	}
do
	if thing then
		print("has", name, #thing:GetDescendants())
	else
		table.insert(problems, name .. " is missing")
	end
end
-- Players have to end up on the map that the loading screen names.
local arena = yard and yard:FindFirstChild("Arena")
local own = if arena then arena:GetAttribute("Map") or "Mechyard" else "no arena"
if own ~= (if kind == "map" then "DryDock" else "Mechyard") then
	table.insert(problems, `this file's arena is {own}, which is wrong for a {kind}`)
end
fs.writeFile(outPath, roblox.serializePlace(map))
print("wrote", outPath, kind)
assert(#problems == 0, table.concat(problems, "\n"))
