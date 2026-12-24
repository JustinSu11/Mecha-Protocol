--!strict
-- The arena maps the game rotates through, and the name players see for each.
local Maps = {}

export type Map = { id: string, name: string, season: number }

-- To add a map for a new season, add one line at the end with that season's number. Never change an id.
Maps.list = table.freeze({
	{ id = "Mechyard", name = "The Mechyard", season = 1 },
	{ id = "DryDock", name = "Dry Dock", season = 1 },
	{ id = "Glacier", name = "Glacier Steps", season = 1 },
	{ id = "Crevasse", name = "The Crevasse", season = 1 },
	{ id = "Fairground", name = "Old Fairground", season = 1 },
	{ id = "WatchHill", name = "Watch Hill", season = 1 },
	{ id = "Caldera", name = "The Caldera", season = 1 },
	{ id = "SlagWorks", name = "Slag Works", season = 1 },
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

function Maps.name(id: string): string?
	for _, map in Maps.list do
		if map.id == id then
			return map.name
		end
	end
	return nil
end

return Maps
