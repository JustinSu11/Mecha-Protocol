-- Puts the four script folders of one commit into a place, and compares them. The same code runs in Studio, inside the plugin
-- that make.luau builds, and in Lune for the try. Nothing here plays, saves or publishes.
local Swap = {}

Swap.FOLDERS = {
	{ "ReplicatedFirst", "Join" },
	{ "ReplicatedStorage", "Shared" },
	{ "ServerScriptService", "Server" },
	{ "StarterPlayer", "StarterPlayerScripts", "Client" },
}

-- A short number for a text, the same in Studio and in Lune.
local function mark(text: string): string
	local sum = 5381
	for at = 1, #text do
		sum = (sum * 33 + string.byte(text, at)) % 4294967296
	end
	return `{#text}:{sum}`
end

-- One line for everything in a folder: its path, its class and the mark of its text.
function Swap.lines(folder: any, name: string, lines: { [string]: string })
	local text = ""
	if folder:IsA("LuaSourceContainer") then
		text = mark(folder.Source)
	elseif folder:IsA("StringValue") then
		text = mark(folder.Value)
	end
	local line = `{folder.ClassName} {text}`
	lines[name] = if lines[name] then lines[name] .. " AND " .. line else line
	for _, child in folder:GetChildren() do
		Swap.lines(child, `{name}/{child.Name}`, lines)
	end
end

local function parentOf(place: any, path: { string }): any
	local spot = place:GetService(path[1])
	for index = 2, #path - 1 do
		spot = assert(spot:FindFirstChild(path[index]), `{path[index]} is missing in the place`)
	end
	return spot
end

-- Everything in the place's four folders, as lines.
function Swap.read(place: any): { [string]: string }
	local lines: { [string]: string } = {}
	for _, path in Swap.FOLDERS do
		for _, child in parentOf(place, path):GetChildren() do
			if child.Name == path[#path] then
				Swap.lines(child, table.concat(path, "/"), lines)
			end
		end
	end
	return lines
end

-- Compares the place with a list of lines. Returns what it says and how many differ.
function Swap.compare(place: any, wanted: { [string]: string }, say: (string) -> ()): number
	local there = Swap.read(place)
	local wrong, same, scripts = 0, 0, 0
	local names = {}
	for name in there do
		names[name] = true
	end
	for name in wanted do
		names[name] = true
	end
	for name in names do
		if there[name] == wanted[name] then
			same += 1
			if string.find(there[name], "Script", 1, true) then
				scripts += 1
			end
		else
			wrong += 1
			if wrong <= 40 then
				say(`CODE DIFFERS {name}: here {there[name] or "nothing"}, wanted {wanted[name] or "nothing"}`)
			end
		end
	end
	say(`CODE {if wrong == 0 then "ok" else "WRONG"}: {same} the same, {scripts} of them scripts, {wrong} differ`)
	return wrong
end

-- Takes the old folders out and puts copies of `pack` in. Returns the old ones with their parents, for undo.
function Swap.put(place: any, pack: any): { { item: any, parent: any } }
	local new = {}
	for _, path in Swap.FOLDERS do
		local copy = assert(pack:FindFirstChild(path[#path]), `{path[#path]} is missing in the pack`):Clone()
		-- They sleep in the pack, or they would run as plugins.
		local all = copy:GetDescendants()
		table.insert(all, copy)
		for _, item in all do
			if item:IsA("BaseScript") then
				item.Disabled = false
			end
		end
		table.insert(new, { item = copy, parent = parentOf(place, path), name = path[#path] })
	end
	local old = {}
	for _, entry in new do
		for _, child in entry.parent:GetChildren() do
			if child.Name == entry.name then
				table.insert(old, { item = child, parent = entry.parent })
				child.Parent = nil
			end
		end
		entry.item.Parent = entry.parent
	end
	return old
end

return Swap
