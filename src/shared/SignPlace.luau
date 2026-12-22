--!strict
-- Where the "Looking for squad" sign goes on the screen, in pixels: over another pilot's head, or beside the match lines
-- for the player's own. The match lines and the buttons are drawn over anything in the world, so no sign may be behind
-- them.
local ScreenFit = require("./ScreenFit")

local SignPlace = {}

-- Clear of the name tag, which starts at the same spot over the head.
SignPlace.ABOVE_TAG = 106
-- The least room to the match lines and the edges of the screen.
local MARGIN = 6

-- The middle and the bottom edge of the sign over another pilot at `x`. `spotY` is where the name tag starts and
-- `headTop` the top of the head, counted from where Roblox's top bar ends. The sign normally clears the name tag. Close
-- to the pilot it comes down to stay on screen, but never over the face. It goes below `blockers`, such as the match
-- lines, or as little to the side as it can where there is no room below them.
function SignPlace.over(
	x: number,
	spotY: number,
	headTop: number,
	blockers: { ScreenFit.Box },
	screenWidth: number,
	size: Vector2Like
): (number, number)
	local start = math.max(spotY - SignPlace.ABOVE_TAG, MARGIN + size.Y)
	-- A pilot beside the screen has no sign on it.
	if x < 0 or x > screenWidth then
		return x, math.min(start, headTop)
	end
	local half = size.X / 2
	-- The whole sign stays on the screen, also over a pilot at its side.
	x = math.max(half, math.min(x, screenWidth - half))
	local function clearBottom(at: number): number
		local bottom = start
		-- Every step goes below one blocker, so it ends.
		for _ = 1, #blockers do
			for _, box in blockers do
				local isBeside = at - half >= box.x + box.width or at + half <= box.x
				if not isBeside and bottom > box.y and bottom - size.Y < box.y + box.height then
					bottom = box.y + box.height + MARGIN + size.Y
				end
			end
		end
		return bottom
	end
	local places: { number } = { x }
	for _, box in blockers do
		for _, at in { box.x - MARGIN - half, box.x + box.width + MARGIN + half } do
			if at - half >= 0 and at + half <= screenWidth then
				table.insert(places, at)
			end
		end
	end
	table.sort(places, function(a: number, b: number)
		return math.abs(a - x) < math.abs(b - x)
	end)
	for _, at in places do
		local bottom = clearBottom(at)
		if bottom <= headTop then
			return at, bottom
		end
	end
	return x, math.min(start, headTop)
end

-- Where the player's own sign would like to be: under the match lines, or right of them on a phone on its side, where
-- the pilot's head is right under them.
function SignPlace.own(screen: Vector2Like, lines: ScreenFit.Box?, isLow: boolean, size: Vector2Like): ScreenFit.Box
	local x, y = (screen.X - size.X) / 2, MARGIN
	if lines then
		x, y = lines.x + (lines.width - size.X) / 2, lines.y + lines.height + MARGIN
		local beside = lines.x + lines.width + MARGIN
		if isLow and beside + size.X + MARGIN <= screen.X then
			x, y = beside, lines.y
		end
	end
	return { x = math.max(x, MARGIN), y = y, width = size.X, height = size.Y }
end

export type Vector2Like = { X: number, Y: number }

return SignPlace
