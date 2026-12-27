--!strict
-- The arena maps the game rotates through, and the name players see for each. Every map but the one beside the hangar is
-- a place of its own in the experience, with its ground saved in it, because a server would need over a minute to build
-- the ground.
local Maps = {}

-- The map that stands beside the hangar. Its matches run in the hangar's place, so it is always there.
Maps.HOME = "Mechyard"

-- `place` is the id of the map's place. MapPlaces finds it on a server, by `name`. It is 0 while there is none, for the map beside
-- the hangar, and on a player's device.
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

-- The ids of the maps that a match in `season` can be on: the one beside the hangar, and those that have a place.
function Maps.playable(season: number): { string }
	local ids: { string } = {}
	for _, map in Maps.list do
		if map.season <= season and (map.id == Maps.HOME or map.place ~= 0) then
			table.insert(ids, map.id)
		end
	end
	return ids
end

-- The map whose place this is, or nothing for the hangar's place.
function Maps.at(place: number): Map?
	for _, map in Maps.list do
		if map.place == place and place ~= 0 then
			return map
		end
	end
	return nil
end

-- The map that matches in this place are on.
function Maps.on(place: number): Map
	return Maps.at(place) or assert(Maps.get(Maps.HOME), "The map beside the hangar isn't in the list")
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
