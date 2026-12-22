--!strict
-- Keeps a small readout on the screen when the thing it belongs to goes near an edge or past it, such as the energy
-- percent beside the aim mark when the mouse is at the right edge.
local ScreenFit = {}

-- How far to move a box from `at` along one axis so it stays inside the screen. `offset` is where it would like to be
-- from `at`, `size` is its length along the axis and `margin` is the room to leave at each edge. All in pixels.
function ScreenFit.offset(at: number, offset: number, size: number, screen: number, margin: number): number
	local lowest = margin - at
	local highest = math.max(lowest, screen - size - margin - at)
	return math.clamp(offset, lowest, highest)
end

export type Box = { x: number, y: number, width: number, height: number }

-- Where to put a box so it covers none of `blockers`, such as the ADMIN button among the match lines and the buttons at
-- the left edge. It tries `spot` first, then lower down to `bottom`, then the same in a column `gap` right of each thing
-- in its way, from the left to `right`. Without any room it stays at `spot`.
function ScreenFit.free(spot: Box, blockers: { Box }, right: number, bottom: number, gap: number): (number, number)
	local function firstFree(x: number): number?
		local y = spot.y
		-- Every step goes below one blocker, so it ends.
		for _ = 1, #blockers + 1 do
			local lowest: number? = nil
			for _, blocker in blockers do
				local beside = x >= blocker.x + blocker.width or blocker.x >= x + spot.width
				if not beside and y < blocker.y + blocker.height and blocker.y < y + spot.height then
					lowest = math.max(lowest or 0, blocker.y + blocker.height + gap)
				end
			end
			if not lowest then
				return if y + spot.height <= bottom then y else nil
			end
			y = lowest
		end
		return nil
	end
	local columns = { spot.x }
	for _, blocker in blockers do
		local x = blocker.x + blocker.width + gap
		if x > spot.x and x + spot.width <= right then
			table.insert(columns, x)
		end
	end
	table.sort(columns)
	for _, x in columns do
		local y = firstFree(x)
		if y then
			return x, y
		end
	end
	return spot.x, spot.y
end

return ScreenFit
