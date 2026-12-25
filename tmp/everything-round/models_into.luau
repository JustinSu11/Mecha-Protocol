-- Puts today's models of the shared place into a local map file that is older than they are.
-- lune run tmp/everything-round/models_into.luau <copy of the shared place.rbxl> <map.rbxl> <new file.rbxl>
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local fromPath, mapPath, outPath = table.unpack(process.args)
assert(fromPath and mapPath and outPath, "needed: copy of the shared place, map and new file")
assert(not fs.isFile(outPath), "the new file already exists: " .. outPath)
local from = roblox.deserializePlace(fs.readFile(fromPath))
local map = roblox.deserializePlace(fs.readFile(mapPath))

-- The scripts come from place.luau. The pieces of maps, hangar and yard belong to the map file.
local SKIPPED = { ReplicatedStorage = { Shared = true } }
local REPLACED = { ReplicatedStorage = true, ServerStorage = false }
local ALWAYS = { PilotLooks = true }

local function count(thing): string
	return `{#thing:GetChildren()} children, {#thing:GetDescendants()} in all`
end
for service, replace in REPLACED do
	local target = map:GetService(service)
	for _, new in from:GetService(service):GetChildren() do
		if SKIPPED[service] and SKIPPED[service][new.Name] then
			continue
		end
		local old = target:FindFirstChild(new.Name)
		local before = if old then count(old) else "none"
		if old and not (replace or ALWAYS[new.Name]) then
			print(`KEPT {service}.{new.Name}: {before} (shared place: {count(new)})`)
			continue
		end
		if old then
			old:Destroy()
		end
		local copy = new:Clone()
		copy.Parent = target
		assert(#copy:GetDescendants() == #new:GetDescendants(), new.Name .. " was not copied whole")
		print(`TAKEN {service}.{new.Name}: {before}, now {count(copy)}`)
	end
	for _, thing in target:GetChildren() do
		if not from:GetService(service):FindFirstChild(thing.Name) then
			print(`ONLY IN THE MAP {service}.{thing.Name}: {count(thing)}`)
		end
	end
end
fs.writeFile(outPath, roblox.serializePlace(map))
print("MODELS ok:", outPath)
