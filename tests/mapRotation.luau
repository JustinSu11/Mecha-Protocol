--!strict
-- The game rotates through the arena maps: a different one after every match, all of them before any comes back.
local Maps = require("../src/shared/Maps")
local MapRotation = require("../src/server/MapRotation")

local function dice(seed: number): MapRotation.Roll
	local random = seed
	return function(count: number): number
		random = (random * 48271) % 2147483647
		return random % count + 1
	end
end

local function set(ids: { string }): { [string]: boolean }
	local found: { [string]: boolean } = {}
	for _, id in ids do
		assert(not found[id], `{id} came twice in one round`)
		found[id] = true
	end
	return found
end

-- Draws `count` maps, and checks that `peek` told each of them.
local function play(state: MapRotation.State, ids: { string }, count: number): { string }
	local played: { string } = {}
	for _ = 1, count do
		local told = MapRotation.peek(state, ids)
		assert(MapRotation.peek(state, ids) == told, "Looking twice changed the next map")
		local map = MapRotation.next(state, ids)
		assert(map == told, `Peek told {told}, but {map} came`)
		assert(table.find(ids, map), `{map} is not a map`)
		table.insert(played, map)
	end
	return played
end

local function noRepeat(played: { string })
	for at = 2, #played do
		assert(played[at] ~= played[at - 1], `{played[at]} twice in a row`)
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
local names: { [string]: boolean } = {}
for id, name in season1 do
	assert(table.find(ids, id), `{id} is missing`)
	assert(Maps.name(id) == name, `{id} is called {Maps.name(id)}`)
	assert(not names[name])
	names[name] = true
end
assert(Maps.name("Nowhere") == nil)
-- A new season adds 1 to 3 maps and takes none away, and no two maps share a name.
local last = #ids
for season = 2, 10 do
	local more = Maps.inSeason(season)
	assert(#more >= last and #more <= last + 3)
	for _, id in ids do
		assert(table.find(more, id))
	end
	last = #more
end
local every: { [string]: boolean } = {}
for _, id in Maps.inSeason(math.huge) do
	local name = Maps.name(id)
	assert(name and name ~= "" and not every[name], `{id} has no name of its own`)
	every[name] = true
end

-- Every round shows all 8 once, over 1,000 matches and many seeds, and never one twice in a row.
for seed = 1, 300 do
	local played = play(MapRotation.new(ids, dice(seed)), ids, 1000)
	noRepeat(played)
	for start = 1, #played, 8 do
		set(table.move(played, start, start + 7, 1, {}))
	end
end

-- A server starts on a random map.
local firsts: { [string]: boolean } = {}
for seed = 1, 300 do
	firsts[MapRotation.next(MapRotation.new(ids, dice(seed * 7919)), ids)] = true
end
for _, id in ids do
	assert(firsts[id], `No server started on {id}`)
end
-- Unless it is told which one to start on. The round still has every map once.
for seed = 1, 50 do
	local played = play(MapRotation.new(ids, dice(seed), "Caldera"), ids, 8)
	assert(played[1] == "Caldera")
	set(played)
end

-- A season adds 3 maps in the middle of a round: they are part of this round.
local more = table.clone(ids)
for _, id in { "NewA", "NewB", "NewC" } do
	table.insert(more, id)
end
local places: { [number]: boolean } = {}
for seed = 1, 300 do
	for before = 1, 7 do
		local state = MapRotation.new(ids, dice(seed))
		local played = play(state, ids, before)
		-- What was looked at before the maps were added still comes.
		local told = MapRotation.peek(state, ids)
		assert(MapRotation.peek(state, more) == told)
		local rest = play(state, more, 11 - before)
		assert(rest[1] == told)
		for at, map in rest do
			table.insert(played, map)
			if map == "NewA" then
				places[before + at] = true
			end
		end
		assert(#played == 11)
		set(played)
		local later = play(state, more, 22)
		set(table.move(later, 1, 11, 1, {}))
		set(table.move(later, 12, 22, 1, {}))
		table.insert(later, 1, played[11])
		noRepeat(later)
	end
end
for at = 3, 11 do
	assert(places[at], `A new map never came as number {at} of the round`)
end

-- A map that is removed drops out, also when it was the next one.
for seed = 1, 300 do
	local state = MapRotation.new(ids, dice(seed))
	local played = play(state, ids, seed % 8)
	local gone = MapRotation.peek(state, ids)
	local fewer = table.clone(ids)
	table.remove(fewer, table.find(fewer, gone) :: number)
	local rest = play(state, fewer, 7 - #played)
	for _, map in rest do
		table.insert(played, map)
	end
	set(played)
	assert(not table.find(played, gone))
	local later = play(state, fewer, 70)
	for start = 1, 70, 7 do
		set(table.move(later, start, start + 6, 1, {}))
	end
	noRepeat(later)
end

-- Any change of the maps, down to two of them, never shows one twice in a row, and peek still holds.
for seed = 1, 500 do
	local roll = dice(seed)
	local state = MapRotation.new(ids, roll)
	local played: { string } = {}
	for _ = 1, 100 do
		local now: { string } = {}
		for _, id in ids do
			if roll(2) == 1 then
				table.insert(now, id)
			end
		end
		if #now < 2 then
			now = { "Mechyard", "DryDock" }
		end
		table.insert(played, play(state, now, 1)[1])
	end
	noRepeat(played)
end

-- One map is played again and again. None is an error that says why.
local one = { "Mechyard" }
for _, map in play(MapRotation.new(one, dice(1)), one, 5) do
	assert(map == "Mechyard")
end
local shrunk = MapRotation.new(ids, dice(1))
play(shrunk, ids, 3)
play(shrunk, one, 3)
for _, broken in
	{
		function()
			MapRotation.new({}, dice(1))
		end,
		function()
			MapRotation.next(shrunk, {})
		end,
		function()
			MapRotation.peek(shrunk, {})
		end,
	}
do
	local ok, message = pcall(broken)
	assert(not ok and string.find(tostring(message), "no map to play"), tostring(message))
end

-- A map whose ground isn't ready is passed over, and comes as soon as it is. Until then the others take turns, and the
-- same one never twice in a row.
for seed = 1, 300 do
	local state = MapRotation.new(ids, dice(seed))
	local late = MapRotation.peek(state, ids)
	local ready: { [string]: boolean } = {}
	for _, id in ids do
		ready[id] = id ~= late
	end
	local function isReady(id: string): boolean
		return ready[id]
	end
	local played: { string } = {}
	for _ = 1, 20 do
		local map = MapRotation.take(state, ids, isReady)
		assert(map and map ~= late, `{map} came`)
		table.insert(played, map)
		assert(MapRotation.peek(state, ids) == late, "The passed over map lost its place")
	end
	noRepeat(played)
	-- The first 7 are all the others.
	set(table.move(played, 1, 7, 1, {}))
	ready[late] = true
	assert(MapRotation.take(state, ids, isReady) == late)
end
-- With one ready map, it is taken once, and then there is nothing to switch to.
local alone = MapRotation.new(ids, dice(1), "Mechyard")
local function onlyDock(id: string): boolean
	return id == "DryDock"
end
assert(MapRotation.take(alone, ids, onlyDock) == "DryDock")
for _ = 1, 5 do
	assert(MapRotation.take(alone, ids, onlyDock) == nil)
	assert(MapRotation.peek(alone, ids) == "Mechyard")
end

print("ok: map rotation, every map once a round, never twice in a row, new and removed maps, peek")
