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

-- Where to put a box that would like to sit at `spot` so it doesn't cover `blocker`, such as the ADMIN button and the
-- match plate on a phone held sideways. Clear of it, it stays put. Otherwise it goes `gap` to the right of the blocker,
-- level with its top, or `gap` below it where the right side has no room on a screen `screenWidth` wide.
function ScreenFit.clearOf(spot: Box, blocker: Box?, screenWidth: number, gap: number): (number, number)
	if not blocker then
		return spot.x, spot.y
	end
	local apart = spot.x >= blocker.x + blocker.width
		or blocker.x >= spot.x + spot.width
		or spot.y >= blocker.y + blocker.height
		or blocker.y >= spot.y + spot.height
	if apart then
		return spot.x, spot.y
	end
	local right = blocker.x + blocker.width + gap
	if right + spot.width <= screenWidth then
		return right, blocker.y
	end
	return spot.x, blocker.y + blocker.height + gap
end

return ScreenFit
