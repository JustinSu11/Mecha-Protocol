--!strict
-- Pure rules for which squad holds which airlock. A squad is ready while it holds one.
local ReadyCheck = {}

-- How far outside its door a mech counts as trying to get into an airlock. The docks start 240 studs from the doors.
local DOOR_REACH = 130
-- The gap between the platform and the door.
local DOOR_GAP = 10

-- Whether a mech waits at an airlock's door: `across` from the middle of the door, `out` of it into the hangar. A bigger
-- mech can't get its middle as close, so it counts from `beyond` studs farther out.
function ReadyCheck.isAtDoor(across: number, out: number, doorWidth: number, beyond: number): boolean
	return math.abs(across) <= doorWidth / 2 and out >= -DOOR_GAP and out <= DOOR_REACH + beyond
end

-- `aboard` lists every mech standing in an airlock. The first squad in claims the airlock and
-- keeps it while any of its mechs is inside. A squad can hold only one airlock.
function ReadyCheck.update<Airlock, Squad>(
	claims: { [Airlock]: Squad },
	aboard: { { airlock: Airlock, squad: Squad } }
): { [Airlock]: Squad }
	local kept: { [Airlock]: Squad } = {}
	local holding: { [Squad]: boolean } = {}
	for _, entry in aboard do
		if claims[entry.airlock] == entry.squad then
			kept[entry.airlock] = entry.squad
			holding[entry.squad] = true
		end
	end
	for _, entry in aboard do
		if kept[entry.airlock] == nil and not holding[entry.squad] then
			kept[entry.airlock] = entry.squad
			holding[entry.squad] = true
		end
	end
	return kept
end

return ReadyCheck
