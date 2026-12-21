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

return ScreenFit
