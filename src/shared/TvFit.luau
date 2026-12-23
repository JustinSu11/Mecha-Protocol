--!strict
-- How much bigger the screens are drawn on a TV, which is read from across the room.
local TvFit = {}

-- A TV screen is drawn as if it were this tall. At 1080p that makes 15 px text 26 px, the smallest Microsoft's Xbox
-- accessibility guideline 101 allows on a console.
local HEIGHT = 624

-- `height` is the screen's height in real pixels.
function TvFit.scale(isTv: boolean, height: number): number
	return if isTv then math.clamp(height / HEIGHT, 1, 4) else 1
end

return TvFit
