--!strict
-- Picks the arena map of a match. Every match runs on a server of its own, with players from many servers, so there is
-- no fixed order: the map is the one its players haven't been on for the longest time.
local MapRotation = {}

-- `histories` holds, for each player in the match, the maps they were on, the latest one last. A player who is alone
-- sees every map of `ids` before one comes back. `roll` returns a whole number from 1 to `count`.
function MapRotation.forMatch(ids: { string }, histories: { { string } }, roll: (count: number) -> number): string
	assert(#ids > 0, "MapRotation: there is no map to play")
	-- How fresh each map still is in the players' minds: 1 for a player's latest map, 1/2 for the one before it.
	local fresh: { [string]: number } = {}
	for _, history in histories do
		local seen: { [string]: boolean } = {}
		for ago = 1, #history do
			local id = history[#history + 1 - ago]
			if not seen[id] then
				seen[id] = true
				fresh[id] = (fresh[id] or 0) + 1 / ago
			end
		end
	end
	local least = math.huge
	local options: { string } = {}
	for _, id in ids do
		local value = fresh[id] or 0
		if value < least then
			least = value
			table.clear(options)
		end
		if value == least then
			table.insert(options, id)
		end
	end
	return options[roll(#options)]
end

return MapRotation
