--!strict
-- Pure rules for which squad holds which airlock. A squad is ready while it holds one.
local ReadyCheck = {}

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
