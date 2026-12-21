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

-- How far down to put a box that would like to sit at `spot` so it covers none of `blockers`, such as the ADMIN button
-- and the match lines on a phone held sideways. Clear of them it stays put. Otherwise it goes `gap` below the lowest one
-- in its way, never beside one, because the top strip belongs to the clock and the squads.
function ScreenFit.below(spot: Box, blockers: { Box }, gap: number): number
	local sorted = table.clone(blockers)
	table.sort(sorted, function(a: Box, b: Box)
		return a.y < b.y
	end)
	local y = spot.y
	for _, blocker in sorted do
		local beside = spot.x >= blocker.x + blocker.width or blocker.x >= spot.x + spot.width
		if not beside and y < blocker.y + blocker.height and blocker.y < y + spot.height then
			y = blocker.y + blocker.height + gap
		end
	end
	return y
end

return ScreenFit
