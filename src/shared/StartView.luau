--!strict
-- Where the camera starts when a player arrives at their rig in the hangar: where the least stands in the way. Between
-- equally clear spots behind them comes first, then the nearest sides, and in front of them last.
local StartView = {}

-- How many directions around the player are tried.
StartView.DIRECTIONS = 8

-- The order to try them in, as steps around the player away from straight behind, which is 0.
function StartView.order(): { number }
	local steps = { 0 }
	for away = 1, StartView.DIRECTIONS // 2 do
		table.insert(steps, away)
		if away ~= StartView.DIRECTIONS - away then
			table.insert(steps, StartView.DIRECTIONS - away)
		end
	end
	return steps
end

-- The clearest direction, or nothing if the player can't be seen from anywhere. `clear` says how much of the view in a
-- direction is free, and 0 rules it out.
function StartView.pick(clear: (number) -> number): number?
	local best: number?, most = nil, 0
	for _, step in StartView.order() do
		local free = clear(step)
		if free > most then
			best, most = step, free
		end
	end
	return best
end

return StartView
