--!strict
-- Which button a controller lands on when a window opens or the picked button goes away.
local PadPick = {}

-- A button's middle on the screen, in pixels. `isHead` marks the ones in the window's heading, such as its X.
export type Spot = { x: number, y: number, isHead: boolean }

-- Two buttons this close in height are on the same line.
local LINE = 12

-- Near `last` if there was one, so a list that is drawn again keeps the player's place. Otherwise the first button from
-- the top left, and one in the heading only when there is nothing else.
function PadPick.of(spots: { Spot }, last: { x: number, y: number }?): number?
	local best: number? = nil
	for at, spot in spots do
		local other = if best then spots[best] else nil
		if not other then
			best = at
		elseif spot.isHead ~= other.isHead then
			best = if other.isHead then at else best
		elseif last then
			local far = (spot.x - last.x) ^ 2 + (spot.y - last.y) ^ 2
			local otherFar = (other.x - last.x) ^ 2 + (other.y - last.y) ^ 2
			best = if far < otherFar then at else best
		elseif math.abs(spot.y - other.y) > LINE then
			best = if spot.y < other.y then at else best
		else
			best = if spot.x < other.x then at else best
		end
	end
	return best
end

-- The button `step` places from `at` in a row of `count`, round the ends.
function PadPick.step(at: number, step: number, count: number): number
	return (at - 1 + step) % count + 1
end

return PadPick
