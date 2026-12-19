--!strict
-- The way a lobbed shell flies: up out of the tube, over, and straight down on its spot. Only for looks, because the
-- server decides what it hits when it lands.
local Lob = {}

-- How high the curve pulls the shell over both ends, in studs: half of how far it goes, within these limits.
local LOWEST, HIGHEST = 170, 800

-- `share` goes from 0 when it is fired to 1 when it lands.
function Lob.at(from: Vector3, to: Vector3, share: number): Vector3
	local up = Vector3.yAxis * math.clamp((to - from).Magnitude / 2, LOWEST, HIGHEST)
	local left = 1 - share
	return from * left ^ 3
		+ (from + up) * (3 * left ^ 2 * share)
		+ (to + up) * (3 * left * share ^ 2)
		+ to * share ^ 3
end

return Lob
