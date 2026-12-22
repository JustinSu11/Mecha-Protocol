--!strict
-- Where the camera stands so the player's own pilot, with the words over their head, fits in the free part of a screen
-- beside a window. All of it is on the screen, and the words stay below the window's heading.
local PilotTagText = require("./PilotTagText")

local PilotFrame = {}

-- From the middle of the pilot, in studs: down to the feet, and up to the point the words hang from.
local FEET, WORDS_FROM = 3, 4.5
-- The words are as big from any distance. This is how far their top is above that point, in pixels.
local WORDS = PilotTagText.HEIGHT * (PilotTagText.LIFT + 0.5)
-- The room around it all in pixels, and the biggest a stud gets, as a share of the screen's height. In the design the
-- pilot is a third of the screen tall.
local ROOM, BIGGEST = 8, 1 / 15

export type Box = { x: number, y: number, width: number, height: number }

-- How many pixels a stud at the pilot is, on a screen this tall, so everything fits in `free`.
function PilotFrame.scale(free: Box, height: number): number
	local most = (free.height - 2 * ROOM - WORDS) / (FEET + WORDS_FROM)
	return math.clamp(most, 1, height * BIGGEST)
end

-- How far the camera moves right and up from the line through the middle of the pilot, in studs, when a stud there is
-- `scale` pixels. If a wall keeps the camera so close that not all of it fits, the feet are cut off and not the words.
function PilotFrame.shift(free: Box, width: number, height: number, scale: number): (number, number)
	local tall = WORDS + (FEET + WORDS_FROM) * scale
	local top = free.y + math.max(ROOM, (free.height - tall) / 2)
	local middle = top + WORDS + WORDS_FROM * scale
	return (width / 2 - free.x - free.width / 2) / scale, (middle - height / 2) / scale
end

-- How far off the middle of the view a point is, in radians up. It is `up` studs above the point the view turns around,
-- `distance` studs away from a camera that looks down by `down` radians.
local function offset(up: number, distance: number, down: number): number
	return math.atan2(up * math.cos(down), distance - up * math.sin(down))
end

-- How far the camera turns up, in radians, so the words are right below the top of `free`. Unlike a move, a turn works
-- under a roof too. `focus` is how many studs the point the view turns around is above the middle of the pilot, and
-- `slope` is half the height of the picture one stud away.
function PilotFrame.tilt(
	free: Box,
	height: number,
	slope: number,
	distance: number,
	down: number,
	focus: number
): number
	local hook = free.y + ROOM + WORDS - height / 2
	return math.atan(hook * slope / (height / 2)) + offset(WORDS_FROM - focus, distance, down)
end

-- How far away the camera stands, from `nearest` to `farthest` studs, so the feet are on the screen after that turn.
function PilotFrame.away(
	free: Box,
	height: number,
	slope: number,
	down: number,
	focus: number,
	nearest: number,
	farthest: number
): number
	local lowest = math.atan((free.y + free.height - ROOM - height / 2) * slope / (height / 2))
	for distance = nearest, farthest, 0.5 do
		local turned = PilotFrame.tilt(free, height, slope, distance, down, focus)
		if turned - offset(-FEET - focus, distance, down) <= lowest then
			return distance
		end
	end
	return farthest
end

-- How far the view turns around the pilot in radians, so the camera has `needed` studs of room. `room` says how many
-- studs are free when the view is turned that far. It keeps `current` while that works, then tries the smallest turns
-- first. Without enough room on any side it takes the widest one, and only leaves `current` for a stud more.
function PilotFrame.aside(needed: number, room: (number) -> number, current: number): number
	local best, most = current, room(current)
	if most >= needed then
		return current
	end
	most += 1
	for degrees = 0, 180, 15 do
		for _, side in { 1, -1 } do
			local turn = math.rad(degrees * side)
			local free = room(turn)
			if free >= needed then
				return turn
			elseif free > most then
				best, most = turn, free
			end
		end
	end
	return best
end

return PilotFrame
