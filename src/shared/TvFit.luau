--!strict
-- How much bigger the screens are drawn than their design. The design's frames are 1280 by 720, and a bigger window shows
-- them bigger, so a screen looks the same on every monitor. A TV is read from across the room, so it gets bigger still.
local TvFit = {}

local FRAME_WIDTH, FRAME_HEIGHT = 1280, 720
-- A TV screen is drawn as if it were this tall. At 1080p that makes 15 px text 26 px, the smallest Microsoft's Xbox
-- accessibility guideline 101 allows on a console.
local TV_HEIGHT = 624
local MOST = 4

-- `width` and `height` are the screen's in real pixels.
function TvFit.scale(isTv: boolean, width: number, height: number): number
	local fits = if isTv then height / TV_HEIGHT else math.min(width / FRAME_WIDTH, height / FRAME_HEIGHT)
	return math.clamp(fits, 1, MOST)
end

return TvFit
