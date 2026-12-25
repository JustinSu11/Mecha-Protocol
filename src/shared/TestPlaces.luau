--!strict
-- Only in the test build of the private test game, never merged. The server finds the game's places by their names and
-- writes them on Workspace. This puts them into the list of maps, on the server and on every device.
local Maps = require(script.Parent.Maps)

local TestPlaces = {}

local function key(id: string): string
	return `Place{id}`
end

-- `found` is every place of the game, by name. Returns the hangar's id.
function TestPlaces.write(found: { [string]: number }): number?
	for _, map in Maps.list do
		workspace:SetAttribute(key(map.id), found[map.name])
	end
	for name, place in found do
		if string.find(string.lower(name), "hangar", 1, true) then
			return place
		end
	end
	return nil
end

function TestPlaces.read()
	local list: { Maps.Map } = {}
	for _, map in Maps.list do
		local place = workspace:GetAttribute(key(map.id))
		local copy = table.clone(map)
		copy.place = if type(place) == "number" then place else 0
		table.insert(list, copy)
	end
	Maps.list = list
end

return TestPlaces
