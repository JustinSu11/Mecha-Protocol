--!strict
-- The arena maps the game rotates through, and the name players see for each. Every map is a place of its own in the
-- experience, with its ground saved in it, because a server would need over a minute to build the ground.
local Maps = {}

-- `place` is the id of the map's place, and 0 while there is none.
export type Map = { id: string, name: string, season: number, place: number }

-- To add a map for a new season, add one line at the end with that season's number. Never change an id.
Maps.list = table.freeze({
	{ id = "Mechyard", name = "The Mechyard", season = 1, place = 0 },
	{ id = "DryDock", name = "Dry Dock", season = 1, place = 0 },
	{ id = "Glacier", name = "Glacier Steps", season = 1, place = 0 },
	{ id = "Crevasse", name = "The Crevasse", season = 1, place = 0 },
	{ id = "Fairground", name = "Old Fairground", season = 1, place = 0 },
	{ id = "WatchHill", name = "Watch Hill", season = 1, place = 0 },
	{ id = "Caldera", name = "The Caldera", season = 1, place = 0 },
	{ id = "SlagWorks", name = "Slag Works", season = 1, place = 0 },
}) :: { Map }

-- The ids of all maps there are in `season`, in the order of the list.
function Maps.inSeason(season: number): { string }
	local ids: { string } = {}
	for _, map in Maps.list do
		if map.season <= season then
			table.insert(ids, map.id)
		end
	end
	return ids
end

-- The ids of the maps that a match in `season` can be on: those that have a place.
function Maps.playable(season: number): { string }
	local ids: { string } = {}
	for _, map in Maps.list do
		if map.season <= season and map.place ~= 0 then
			table.insert(ids, map.id)
		end
	end
	return ids
end

-- The map whose place this is, or nothing for the place with the hangar.
function Maps.at(place: number): Map?
	for _, map in Maps.list do
		if map.place == place and place ~= 0 then
			return map
		end
	end
	return nil
end

function Maps.get(id: string): Map?
	for _, map in Maps.list do
		if map.id == id then
			return map
		end
	end
	return nil
end

return Maps
