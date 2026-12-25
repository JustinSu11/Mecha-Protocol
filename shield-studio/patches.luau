-- What both test places change in the scripts of the game, only in a local copy.
local fs = require("@lune/fs")
local roblox = require("@lune/roblox")
local patches = {}

function patches.at(place, path: { string })
	local spot = place:GetService(path[1])
	for index = 2, #path do
		spot = spot and spot:FindFirstChild(path[index])
	end
	return assert(spot, "missing: " .. table.concat(path, "."))
end

-- Changes one place in a script.
function patches.patch(item, from: string, to: string)
	local source = item.Source
	local first, last = string.find(source, from, 1, true)
	assert(first and not string.find(source, from, last + 1, true), `{item.Name} doesn't have this once: {from}`)
	item.Source = string.sub(source, 1, first - 1) .. to .. string.sub(source, last + 1)
end

function patches.add(class: string, name: string, file: string, parent)
	local before = parent:FindFirstChild(name)
	if before then
		before:Destroy()
	end
	local made = roblox.Instance.new(class)
	made.Name = name
	made.Source = fs.readFile("shield-studio/" .. file)
	made.Parent = parent
end

-- Until the three meshes are uploaded, a local copy reads them from a folder of Studio: first by their address, the way the
-- game will, and if Roblox refuses that, as copies of MeshParts in ReplicatedStorage.ShieldMeshes.
function patches.meshes(map)
	local storage = map:GetService("ReplicatedStorage")
	local before = storage:FindFirstChild("ShieldMeshes")
	if before then
		before:Destroy()
	end
	local folder = roblox.Instance.new("Folder")
	folder.Name = "ShieldMeshes"
	for _, item in roblox.deserializeModel(fs.readFile("shield-studio/meshes.rbxmx")) do
		item.Parent = folder
	end
	assert(#folder:GetChildren() == 6, "six meshes expected")
	folder.Parent = storage
	local ids = patches.at(map, { "ReplicatedStorage", "Shared", "FxMeshes" })
	if not ids.Source:find("rbxassetid", 1, true) then
		local lines = ""
		for _, name in { "ShieldBall", "ShieldLines", "ShieldTile" } do
			lines ..= `\t{name} = "rbxasset://textures/mecha-shield-test/{name}.mesh",\n`
		end
		patches.patch(
			ids,
			"local FxMeshes: { [string]: string } = {}",
			"local FxMeshes: { [string]: string } = {\n" .. lines .. "}"
		)
		print("the meshes come from the Studio folder")
	end
	local loader = patches.at(map, { "StarterPlayer", "StarterPlayerScripts", "Client", "EffectMeshes" })
	patches.patch(loader, "local TRIES, WAITS = 4, 3", "local TRIES, WAITS = 1, 0")
	patches.patch(
		loader,
		"\t\t\tloaded[name] = made\n",
		"\t\t\tloaded[name] = made\n\t\t\tprint(`COMB mesh {name}: made from its id, {made.Size}`)\n"
	)
	patches.patch(
		loader,
		"\twarn(`The mesh {name} of an effect didn't load: {problem}`)\n",
		"\tprint(`COMB mesh {name}: not from its id ({problem}), so from ShieldMeshes`)\n"
			.. '\tloaded[name] = (ReplicatedStorage:WaitForChild("ShieldMeshes") :: any)[name]:Clone()\n'
	)
	-- With the attribute CombOff, the bubble is the plain one from before.
	patches.patch(
		loader,
		"\tlocal mesh = loaded[name]\n",
		'\tlocal mesh = if workspace:GetAttribute("CombOff") == true and name ~= "ShieldTile" then nil else loaded[name]\n'
	)
	patches.patch(
		loader,
		"local loaded: { [string]: MeshPart } = {}",
		"local loaded: { [string]: MeshPart } = {};\n(_G :: any).CombMeshes = loaded"
	)
end

-- Every mech has a shield of 300, like one with a Junk shield part, and ShieldStorm fills it again after it broke.
function patches.shields(map)
	patches.patch(
		patches.at(map, { "ReplicatedStorage", "Shared", "Damage" }),
		"	local strongest = 0\n",
		"	local strongest = 300\n"
	)
	-- The speed test makes extra bubbles the way the game makes them.
	local client = patches.at(map, { "StarterPlayer", "StarterPlayerScripts", "Client" })
	patches.patch(
		client:FindFirstChild("Shields"),
		"\nreturn Shields",
		"\n(_G :: any).CombBubble = makeBubble\nreturn Shields"
	)
	-- The speed test of the arena starts only some scripts of the game.
	local arena = client.Parent:FindFirstChild("ArenaPlayClient")
	if arena then
		patches.patch(arena, '"Hits", ', '"Hits", "Shields", ')
		print("the arena's test starts the shields too")
	end
	patches.add("Script", "ShieldStorm", "ShieldStorm.server.luau", map:GetService("ServerScriptService"))
	patches.add(
		"LocalScript",
		"CombSpeed",
		"CombSpeed.client.luau",
		patches.at(map, { "StarterPlayer", "StarterPlayerScripts" })
	)
end

return patches
