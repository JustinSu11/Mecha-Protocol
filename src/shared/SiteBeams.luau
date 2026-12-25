--!strict
-- How wide and how clear the light over a place of the arena is, by how far away the player is. The light shows the way from
-- anywhere on the map, so it's a thin line on the screen from every distance. Up close it would be a wall of colored glass
-- across the view, so there it goes out: whoever stands under the mast has found the place.
local SiteBeams = {}

-- The bright middle is this share of the distance wide, which is about 5 pixels on a screen that is 900 high, and never
-- narrower or wider than this, in studs.
local SHARE, THINNEST, WIDEST = 0.0075, 5, 55
-- It starts to show from this far on, and shines in full from this far on.
local GONE, FULL = 500, 1500
-- It changes in this many steps, so most beams don't change at all while a mech walks.
local STEPS = 10

function SiteBeams.width(distance: number): number
	return math.clamp(distance * SHARE, THINNEST, WIDEST)
end

-- From 0, gone, to 1.
function SiteBeams.strength(distance: number): number
	return math.round(math.clamp((distance - GONE) / (FULL - GONE), 0, 1) * STEPS) / STEPS
end

return SiteBeams
