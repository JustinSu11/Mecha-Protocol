--!strict
-- How long the line from a mech to its camera should be, so scrap passing behind the mech doesn't make the view jump.
local CameraBoom = {}

-- How far the camera could be from the mech `time` seconds from now without a wall in between.
export type Ahead = { time: number, clear: number }

-- How fast the camera goes back out: it covers most of the way in 1 / OUT seconds.
local OUT = 3
-- Going in, the camera aims to be there this many times sooner than the wall.
local EARLY = 2

-- How far out the player zoomed. Roblox's camera is `distance` away now, but it snaps in when something is behind the
-- mech, so a distance below `nearest`, the closest zoom, is never the player's choice. `last` is the zoom before.
-- While `held`, such as near walls or on a lift, the camera can have snapped in, so only a longer distance counts.
function CameraBoom.zoom(last: number, distance: number, nearest: number, held: boolean): number
	return math.max(distance, if held then last else nearest)
end

-- How high the mech reaches, for this frame. It is measured a few times a second and changes while a mech tilts on a hill, so
-- the camera goes there smoothly instead of in jumps.
function CameraBoom.settle(last: number, measured: number, step: number): number
	return last + (measured - last) * (1 - math.exp(-OUT * step))
end

-- The length for this frame. `last` is the one before, `wanted` is what the player zoomed to and `clear` is how far
-- the camera can be right now. It never goes past `clear`, so the camera never ends up behind a wall.
function CameraBoom.next(last: number, wanted: number, clear: number, ahead: { Ahead }, step: number): number
	local from = math.min(last, wanted)
	local target = math.min(wanted, clear)
	local length = from
	for _, spot in ahead do
		target = math.min(target, spot.clear)
		if spot.clear < from then
			local share = 1 - math.exp(-EARLY * step / spot.time)
			length = math.min(length, from + (spot.clear - from) * share)
		end
	end
	if target > from then
		length = from + (target - from) * (1 - math.exp(-OUT * step))
	end
	return math.min(length, clear)
end

return CameraBoom
