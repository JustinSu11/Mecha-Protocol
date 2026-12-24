--!strict
-- Where the camera starts when a player arrives at their rig in the hangar: where the least stands in the way. Between
-- equally clear spots, the one behind them and turned a little to the builder's desk comes first, then straight behind,
-- then the nearest sides, and in front of them last.
local StartView = {}

-- How many directions around the player are tried.
StartView.DIRECTIONS = 8
-- How far the first choice is turned to the builder's desk, in degrees. Straight from behind, the menu at the left edge
-- covers the desk's BUILD sign.
local TO_DESK = 20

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

-- The step that is turned a little to the builder's desk, for a desk on the player's left or right.
function StartView.toDesk(isLeft: boolean): number
	return (if isLeft then 1 else -1) * TO_DESK / 360 * StartView.DIRECTIONS
end

-- The clearest direction, or nothing if the player can't be seen from anywhere. `clear` says how much of the view in a
-- direction is free, and 0 rules it out. `first` is a step to try before the others.
function StartView.pick(clear: (number) -> number, first: number?): number?
	local steps = StartView.order()
	if first then
		table.insert(steps, 1, first)
	end
	local best: number?, most = nil, 0
	for _, step in steps do
		local free = clear(step)
		if free > most then
			best, most = step, free
		end
	end
	return best
end

return StartView
