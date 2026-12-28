--!strict
-- Finds the Roblox place of each arena map by its name. So a map comes into the game as soon as its place is published
-- under the name it has in Maps, and nobody has to write its id into the code.
local AssetService = game:GetService("AssetService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Maps = require(ReplicatedStorage.Shared.Maps)

local MapPlaces = {}

local TRIES, AGAIN_AFTER = 3, 1
-- Nobody can play before a hangar server knows this, so it never waits longer than this many seconds.
local LONGEST = 8

local function read(): { [string]: number }
	local found: { [string]: number } = {}
	local pages = AssetService:GetGamePlacesAsync() :: StandardPages
	while true do
		for _, entry in pages:GetCurrentPage() :: { { Name: string, PlaceId: number } } do
			found[entry.Name] = entry.PlaceId
		end
		if pages.IsFinished then
			return found
		end
		pages:AdvanceToNextPageAsync()
	end
end

-- Puts the places into the list of maps. Returns whether there is a map that has one. It waits for Roblox.
function MapPlaces.find(): boolean
	local isAny, isDone = false, false
	task.spawn(function()
		for try = 1, TRIES do
			local ok, found = pcall(read)
			if ok then
				local list: { Maps.Map } = {}
				for _, map in Maps.list do
					local copy = table.clone(map)
					-- The map beside the hangar has no place of its own, whatever the hangar's place is called.
					copy.place = if map.id == Maps.HOME then 0 else found[map.name] or 0
					isAny = isAny or copy.place ~= 0
					table.insert(list, copy)
				end
				Maps.list = list
				break
			end
			warn(`The places of the maps can't be read, try {try}: {found}`)
			if try < TRIES then
				task.wait(AGAIN_AFTER)
			end
		end
		isDone = true
	end)
	local since = os.clock()
	while not isDone and os.clock() - since < LONGEST do
		task.wait()
	end
	return isAny
end

return MapPlaces
