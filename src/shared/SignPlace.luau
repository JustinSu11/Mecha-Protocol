--!strict
-- Where the "Looking for squad" sign goes on the screen, in pixels: over another pilot's head, or beside the match lines
-- for the player's own. Those lines are drawn over anything in the world, so no sign may be behind them.
local ScreenFit = require("./ScreenFit")

local SignPlace = {}

-- Clear of the name tag, which starts at the same spot over the head.
SignPlace.ABOVE_TAG = 106
-- The least room to the match lines and the edges of the screen.
local MARGIN = 6

-- The middle and the bottom edge of the sign over another pilot at `x`. `spotY` is where the name tag starts, `headTop`
-- the top of the head and `bar` where Roblox's top bar ends. The sign normally clears the name tag. Close to the pilot
-- it comes down to stay on screen, but never over the face. Where the match lines leave no room for it, it goes beside
-- them.
function SignPlace.over(
	x: number,
	spotY: number,
	headTop: number,
	bar: number,
	lines: ScreenFit.Box?,
	width: number,
	height: number
): (number, number)
	local wanted = spotY - SignPlace.ABOVE_TAG
	local function under(top: number): number
		return math.max(wanted, top + MARGIN + height)
	end
	if lines then
		local left, right = lines.x - MARGIN - width / 2, lines.x + lines.width + MARGIN + width / 2
		if x > left and x < right then
			local bottom = under(lines.y + lines.height)
			if bottom <= headTop then
				return x, bottom
			end
			x = if x < lines.x + lines.width / 2 then left else right
		end
	end
	return x, math.min(under(bar), headTop)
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
