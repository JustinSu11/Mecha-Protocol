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
	made.Source = fs.readFile("comb-studio/" .. file)
	made.Parent = parent
end

-- Until the two new pictures are uploaded, a local copy reads them from a folder of Studio.
function patches.pictures(map)
	local images = patches.at(map, { "ReplicatedStorage", "Shared", "FxImages" })
	for _, name in { "HexShard", "Hexagon" } do
		if not images.Source:find(`{name} = `, 1, true) then
			local line = `\t{name} = "rbxasset://textures/mecha-comb-test/{name}.png",\n`
			patches.patch(images, "\tJet1 = ", line .. "\tJet1 = ")
			print("from the Studio folder:", name)
		end
	end
	return images
end

-- Every mech has a shield of 300, like one with a Junk shield part, and ShieldStorm fills it again after it broke.
function patches.shields(map)
	patches.patch(
		patches.at(map, { "ReplicatedStorage", "Shared", "Damage" }),
		"	local strongest = 0\n",
		"	local strongest = 300\n"
	)
	patches.add("Script", "ShieldStorm", "ShieldStorm.server.luau", map:GetService("ServerScriptService"))
	patches.add(
		"LocalScript",
		"CombSpeed",
		"CombSpeed.client.luau",
		patches.at(map, { "StarterPlayer", "StarterPlayerScripts" })
	)
end

return patches
