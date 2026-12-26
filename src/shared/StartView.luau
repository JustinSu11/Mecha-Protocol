--!strict
-- Where the camera starts when a player arrives at their rig in the hangar: behind them and turned a little to the
-- builder's desk, if that is clear enough. Otherwise where the least stands in the way, and between equally clear spots
-- straight behind comes first, then the nearest sides, and in front of them last.
local StartView = {}

-- How many directions around the player are tried.
StartView.DIRECTIONS = 8
-- How far the first choice is turned to the builder's desk, in degrees. Straight from behind, the menu at the left edge
-- covers the desk's BUILD sign.
local TO_DESK = 20
-- How much of that view has to be free.
local ENOUGH = 0.75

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
-- direction is free, from 0, which rules it out, to 1. `first` is a step that wins as soon as it is clear enough: a post
-- of the rig at the edge of it doesn't matter, but one in front of the player does.
function StartView.pick(clear: (number) -> number, first: number?): number?
	if first and clear(first) >= ENOUGH then
		return first
	end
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
