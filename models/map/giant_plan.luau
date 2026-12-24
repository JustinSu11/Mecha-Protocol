--!nocheck
-- Where everything in the hangar stands: a ring of 32 bays with one yard in the middle. giant_bay.luau, giant_yard.luau,
-- giant_ring.luau and giant_outside.luau read it, so it has to lie next to them in Studio too. bay.py reads some of the numbers from
-- this file, each on a line of its own. docs/maps/giant-bay.md has the reasons.
--
-- All distances are in studs from the middle of the hangar, unless a line says otherwise.
local Plan = {}

-- The middle of the hangar, from the pivot of SoloYard. The two arenas have their middles at (-8,100, -4,000) and (8,100, -4,000),
-- and nothing of them comes closer to the middle of the hangar than 5,980.
Plan.X, Plan.Z = 0, 7500
-- The hangar, with the ground around it and the foundry, ends here.
Plan.FAR = 5900

-- The bays, and the angle between two of them, in degrees. It makes a bay about 822 studs wide at its dock.
Plan.BAYS = 32
Plan.STEP = 11.25
-- The wall that the yard sees, the wall of the hall with the doorways, the middle of a dock, and the outer wall of the hall. The
-- yard is as wide as the arena that stood here until 2026-12-24, and its walls are called after it.
Plan.ARENA = 3202
Plan.DOOR = Plan.ARENA + 373
Plan.DOCK = Plan.ARENA + 968
Plan.WALL = Plan.ARENA + 1278

-- The yard, from the inside out: the stage with eight sides, each this far out, and how high its deck is.
Plan.STAGE, Plan.STAGE_HIGH = 330, 64
-- The road for the train, from its inner to its outer edge.
Plan.ROAD, Plan.ROAD_END = 800, 1160
-- The practice targets, in eight groups.
Plan.TARGETS = 1400
-- Where bots wait for the match, straight ahead of their dock. New players get led there too.
Plan.WAIT = 2300
-- The dark room under the yard, which mechs sink into at the start of a match: how far its walls stand out, and how deep its floor
-- lies. A mech of 330 studs at the edge of the yard reaches 3,435. Roblox destroys what falls below -500.
Plan.BASEMENT, Plan.BASEMENT_DEEP = 3480, 490
-- How high weapons work. The arena that stood here was as wide, and its dome ended about there.
Plan.YARD_HEIGHT = 1600

-- Which way a bay lies from the middle of the hangar, in degrees. `beside` goes that many bays along the ring, so 0.5 is the line
-- between it and the next one.
function Plan.turn(slot, beside)
	return (slot - 1 + (beside or 0)) * Plan.STEP
end

-- The middle of the hangar in a place, on the floor.
function Plan.middle(yard)
	return CFrame.new(yard:GetPivot().Position) * CFrame.new(Plan.X, 0, Plan.Z)
end

-- The axes of a bay: x along the ring, y up, z away from the middle.
function Plan.axes(yard, slot, beside)
	return Plan.middle(yard) * CFrame.Angles(0, math.rad(Plan.turn(slot, beside)), 0)
end

return Plan
