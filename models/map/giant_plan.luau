--!nocheck
-- Where the 32 bays of the hangar stand around the arena. giant_bay.luau, giant_practice.luau, giant_ring.luau and
-- giant_outside.luau read it, so it has to lie next to them in Studio too. docs/maps/giant-bay.md has the reasons.
--
-- The bays stand in halls, side by side, and plain wall closes the ring between two halls.
local Plan = {}

-- Bays, and how many of them share a hall.
Plan.BAYS, Plan.HALL = 32, 32
-- The angle between two bays of a hall, in degrees. It makes a bay about 822 studs wide at its dock.
Plan.STEP = 11.25
-- Distances from the middle of the arena, in studs: the wall that the arena sees, the hangar doors, the middle of a dock, and
-- the outer wall of the hall.
Plan.ARENA = 3202
Plan.DOOR = Plan.ARENA + 373
Plan.DOCK = Plan.ARENA + 968
Plan.WALL = Plan.ARENA + 1278
-- Each practice arena lies behind the middle of a hall, between this bay and the next one.
Plan.PRACTICE = {}
for index = 1, Plan.BAYS / 4 do
	Plan.PRACTICE[index] = 4 * index - 2
end
-- One hall that goes all the way around has no ends.
local isRound = Plan.HALL == Plan.BAYS

-- Which way a bay lies from the middle of the arena, in degrees. `beside` goes that many bays along its own hall, so 0.5 is
-- the line between it and the next one. The first hall is around 0.
function Plan.turn(slot, beside)
	if isRound then
		return (slot - 1 + (beside or 0)) * Plan.STEP
	end
	local hall = math.ceil(slot / Plan.HALL)
	local place = slot - (hall - 1) * Plan.HALL
	return (hall - 1) * 360 * Plan.HALL / Plan.BAYS + (place - (Plan.HALL + 1) / 2 + (beside or 0)) * Plan.STEP
end

-- The side of a bay on which its hall ends, "Left" or "Right", if it does.
function Plan.endOf(slot)
	return if isRound then nil elseif slot % Plan.HALL == 1 then "Left" elseif slot % Plan.HALL == 0 then "Right" else nil
end

-- The side of a bay with the way into a practice arena, if it has one.
function Plan.practiceOf(slot)
	return if table.find(Plan.PRACTICE, slot)
		then "Right"
		elseif table.find(Plan.PRACTICE, slot - 1) then "Left"
		else nil
end

return Plan
