--!strict
-- How much of a burst reaches a part near where a shot lands.
local MechLayout = require("./MechLayout")

local Splash = {}

-- The share of the damage that is left at the edge of the burst.
Splash.EDGE = 0.25
-- How far above the aimed spot a lobbed shot starts to fall, in studs. Taller than a mech, and lower than the edge
-- of the dome, so it never lands on the dome instead.
Splash.DROP = MechLayout.MAX_SIZE + 50

-- The full damage where it lands, less the further away, and nothing past the burst.
function Splash.share(distance: number, radius: number): number
	if distance > radius then
		return 0
	end
	return 1 - (1 - Splash.EDGE) * distance / radius
end

return Splash
