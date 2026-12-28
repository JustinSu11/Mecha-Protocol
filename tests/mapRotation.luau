--!strict
-- The game rotates through as many arena maps as Robocraft had, 8, and each match gets the one its players haven't been
-- on for the longest time.
local MapRotation = require("../src/server/MapRotation")
local Maps = require("../src/shared/Maps")

local function dice(seed: number): (number) -> number
	local random = seed
	return function(count: number): number
		random = (random * 48271) % 2147483647
		return random % count + 1
	end
end

-- The 8 maps of season 1.
local season1 = {
	Mechyard = "The Mechyard",
	DryDock = "Dry Dock",
	Glacier = "Glacier Steps",
	Crevasse = "The Crevasse",
	Fairground = "Old Fairground",
	WatchHill = "Watch Hill",
	Caldera = "The Caldera",
	SlagWorks = "Slag Works",
}
local ids = Maps.inSeason(1)
assert(#ids == 8, `Season 1 has {#ids} maps`)
for id, name in season1 do
	assert(table.find(ids, id), `{id} is missing`)
	local map = Maps.get(id)
	assert(map and map.name == name, `{id} has another name`)
end
assert(Maps.get("Nowhere") == nil)

-- A new season adds 1 to 3 maps and takes none away.
local seasons: { [number]: number } = {}
for _, map in Maps.list do
	seasons[map.season] = (seasons[map.season] or 0) + 1
end
for season, count in seasons do
	assert(season == 1 or count <= 3, `Season {season} adds {count} maps`)
end

-- No two maps share an id, a name or a place.
local taken: { [string | number]: boolean } = {}
for _, map in Maps.list do
	for _, value in { map.id :: string | number, map.name, map.place } do
		assert(value == 0 or not taken[value], `{value} is there twice`)
		taken[value] = true
	end
end

-- A match can only be on a finished map: The Mechyard, which stands beside the hangar, and those that have a place of
-- their own by the season they come in. A place tells which map it is.
do
	local list = Maps.list :: { any }
	Maps.list = {
		{ id = "One", name = "One", season = 1, place = 0 },
		{ id = "Two", name = "Two", season = 1, place = 22 },
		{ id = "Three", name = "Three", season = 2, place = 33 },
		{ id = "Mechyard", name = "The Mechyard", season = 1, place = 0 },
	} :: any
	assert(table.concat(Maps.playable(1), " ") == "Two Mechyard")
	assert(table.concat(Maps.playable(2), " ") == "Two Three Mechyard")
	local at = Maps.at(33)
	assert(at and at.id == "Three" and Maps.at(44) == nil)
	assert(Maps.at(0) == nil, "A map without a place is everywhere")
	assert(Maps.on(33).id == "Three" and Maps.on(44).id == "Mechyard", "The hangar's place has another map beside it")
	Maps.list = list :: any
end

-- Plays `count` matches with the same players, who remember their last `remember` maps.
local function play(
	maps: { string },
	histories: { { string } },
	count: number,
	remember: number,
	seed: number
): { string }
	local roll = dice(seed)
	local played: { string } = {}
	for _ = 1, count do
		local map = MapRotation.forMatch(maps, histories, roll)
		assert(table.find(maps, map), `{map} is not a map`)
		table.insert(played, map)
		for _, history in histories do
			table.insert(history, map)
			if #history > remember then
				table.remove(history, 1)
			end
		end
	end
	return played
end

-- A player who is alone, or a squad that stays together, gets all 8 before one comes back.
for seed = 1, 200 do
	for _, players in { 1, 3 } do
		local histories: { { string } } = {}
		for index = 1, players do
			histories[index] = {}
		end
		local played = play(ids, histories, 80, 7, seed)
		for at = 1, #played do
			for before = math.max(1, at - 7), at - 1 do
				assert(played[at] ~= played[before], `{played[at]} came back after {at - before} matches`)
			end
		end
	end
end

-- Nobody has to start on the same map.
local firsts: { [string]: boolean } = {}
for seed = 1, 300 do
	firsts[MapRotation.forMatch(ids, { {} }, dice(seed * 7919))] = true
end
for _, id in ids do
	assert(firsts[id], `Nobody started on {id}`)
end

-- Players who were on different maps get one that is new to all of them, as long as there is one.
local others = { { "Mechyard", "DryDock", "Glacier" }, { "Caldera", "Crevasse" }, { "WatchHill", "SlagWorks" } }
for seed = 1, 50 do
	assert(MapRotation.forMatch(ids, others, dice(seed)) == "Fairground")
end
-- And else never the one that most of them have just come from.
local tired = { { "Mechyard", "DryDock" }, { "Mechyard", "DryDock" }, { "DryDock", "Mechyard" } }
for seed = 1, 50 do
	assert(MapRotation.forMatch({ "Mechyard", "DryDock" }, tired, dice(seed)) == "Mechyard")
end

-- A new map of the next season comes up at once for players who know all the others.
local known = table.clone(ids)
table.insert(ids, "NewOne")
assert(MapRotation.forMatch(ids, { known }, dice(5)) == "NewOne")

-- One map is enough, and a map that is gone from the game doesn't come back.
assert(MapRotation.forMatch({ "Mechyard" }, { { "Mechyard" }, { "OldOne" } }, dice(3)) == "Mechyard")

print("ok: map rotation, all 8 maps before one comes back")
