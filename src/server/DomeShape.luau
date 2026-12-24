--!strict
-- The shape of the forcefield domes over the arena and the hangar's yard, without any Roblox objects. They are made of
-- rings of flat panels. `radius` is how far out a dome starts and `height` how far it rises above its base. Every other
-- height is measured from the floor below it, in studs.
local DomeShape = {}

DomeShape.SIDES = 32
-- A dome starts inside the top of the wall around it. The openings in the hangar's wall are 350 studs high and the wall
-- is 440 (docs/maps/giant-bay.md), so it starts between the two.
DomeShape.BASE = 412
-- How far the arena's dome rises above that.
DomeShape.ARENA = 3175
-- How far up the dome each ring starts, in degrees. A flat panel closes the top.
local RINGS = { 0, 12, 26, 42, 58, 72, 83 }
-- A mech may be this far past the dome before it counts as outside.
local MARGIN = 60
-- Nobody honest is this far under the arena's floor. Its lowest ground is 82 studs down (measured in Studio on
-- 2026-12-24) and the bottoms of the lifts' shafts 227. The new arena for bigger mechs goes 180 and 352 down.
DomeShape.DEEPEST = 420

-- `out` is how far the middle of a panel is from the middle of the arena, and `tilt` how far its top leans inward,
-- in radians.
export type Panel = { y: number, out: number, tilt: number, width: number, length: number }
-- The corners between the panels: how high they are and how far out.
export type Corner = { y: number, out: number }

local function edge(radius: number, height: number, degrees: number): (number, number)
	local angle = math.rad(degrees)
	return radius * math.cos(angle), DomeShape.BASE + height * math.sin(angle)
end

-- One panel for each ring, from the bottom up. Every side of the dome has the same ones.
function DomeShape.panels(radius: number, height: number): { Panel }
	local panels: { Panel } = {}
	for ring = 1, #RINGS - 1 do
		local lowOut, lowY = edge(radius, height, RINGS[ring])
		local highOut, highY = edge(radius, height, RINGS[ring + 1])
		local inward, up = lowOut - highOut, highY - lowY
		panels[ring] = {
			y = (lowY + highY) / 2,
			out = (lowOut + highOut) / 2,
			tilt = math.atan2(inward, up),
			-- As wide as its lower edge, so its upper corners reach into the panels next to it and leave no gap.
			width = 2 * lowOut * math.tan(math.pi / DomeShape.SIDES),
			length = math.sqrt(inward ^ 2 + up ^ 2),
		}
	end
	return panels
end

function DomeShape.corners(radius: number, height: number): { Corner }
	local corners: { Corner } = {}
	for ring, degrees in RINGS do
		local out, y = edge(radius, height, degrees)
		corners[ring] = { y = y, out = out / math.cos(math.pi / DomeShape.SIDES) }
	end
	return corners
end

-- Whether a place is under the dome. `out` is how far it is from the middle of the arena. Lower than the dome, the
-- walls of the ring decide, down to a mech that has sunk under the ground, where nobody could hit it.
function DomeShape.holds(radius: number, height: number, out: number, y: number): boolean
	if y <= DomeShape.BASE then
		return y >= -DomeShape.DEEPEST
	end
	local wide, high = out / (radius + MARGIN), (y - DomeShape.BASE) / (height + MARGIN)
	return wide * wide + high * high <= 1
end

return DomeShape
