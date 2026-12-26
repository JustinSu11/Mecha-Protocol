--!strict
-- Where a mech on a test drive may be put in the hangar's yard: a little farther out than a practice target, facing it.
-- The server takes the first of these with room for the mech.
local YardSpot = {}

export type Point = { x: number, z: number }
export type Spot = { x: number, z: number, faceX: number, faceZ: number }

-- How far beyond a target a mech may stand, and how far to the side of it, in studs. The first are tried first.
local AWAY = { 450, 750, 1050 }
local ASIDE = { 0, -300, 300 }
-- No spot comes closer to the yard's edge than this, so that the biggest mech still stands inside.
local MARGIN = 250
-- Without targets on the map, the spots are around this share of the way out to the edge.
local BARE_OUT = 0.3

-- Every spot, the ones by the target closest to the player's dock first. `home` is where that dock is.
function YardSpot.candidates(middle: Point, radius: number, targets: { Point }, home: Point): { Spot }
	local function outward(from: Point): (number, number)
		local x, z = from.x - middle.x, from.z - middle.z
		local long = math.sqrt(x * x + z * z)
		if long < 0.01 then
			return 0, 1
		end
		return x / long, z / long
	end
	local near = table.clone(targets)
	if #near == 0 then
		local x, z = outward(home)
		near[1] = { x = middle.x + x * radius * BARE_OUT, z = middle.z + z * radius * BARE_OUT }
	end
	table.sort(near, function(a: Point, b: Point)
		return (a.x - home.x) ^ 2 + (a.z - home.z) ^ 2 < (b.x - home.x) ^ 2 + (b.z - home.z) ^ 2
	end)
	local spots: { Spot } = {}
	for _, target in near do
		local x, z = outward(target)
		for _, away in AWAY do
			for _, aside in ASIDE do
				local at = { x = target.x + x * away - z * aside, z = target.z + z * away + x * aside }
				if (at.x - middle.x) ^ 2 + (at.z - middle.z) ^ 2 <= (radius - MARGIN) ^ 2 then
					table.insert(spots, { x = at.x, z = at.z, faceX = target.x, faceZ = target.z })
				end
			end
		end
	end
	return spots
end

return YardSpot
