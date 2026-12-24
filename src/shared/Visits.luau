--!strict
-- Pure rules for being near friends in the hangar: which free dock a friend who joins gets, who the Travel menu lists,
-- and where a pilot arrives at another one's dock. The ring is wide, so all of it goes by where the docks are.
local Visits = {}

-- The Travel menu lists no more people than this.
Visits.MOST = 6
-- How far a pilot arrives from the other one's rig, in studs. Claude's choice: a few steps, and nearer only if a mech
-- stands there.
Visits.STEPS = { 12, 9, 6 }

export type Person = { id: number, at: Vector3, isFriend: boolean }

-- Which of the spots is closest to any of these places. Nil if there is no spot or no place.
function Visits.nearest(spots: { Vector3 }, near: { Vector3 }): number?
	local best: number?, closest = nil, math.huge
	for index, spot in spots do
		for _, at in near do
			local away = (spot - at).Magnitude
			if away < closest then
				best, closest = index, away
			end
		end
	end
	return best
end

-- The user IDs that the Travel menu lists, seen from a player's own dock: friends first, then the nearest dock first.
function Visits.list(own: Vector3, people: { Person }): { number }
	local sorted = table.clone(people)
	table.sort(sorted, function(a: Person, b: Person)
		if a.isFriend ~= b.isFriend then
			return a.isFriend
		end
		local one, other = (a.at - own).Magnitude, (b.at - own).Magnitude
		-- Docks across the ring can be as far as each other.
		return one < other or (one == other and a.id < b.id)
	end)
	local ids: { number } = {}
	for index = 1, math.min(#sorted, Visits.MOST) do
		ids[index] = sorted[index].id
	end
	return ids
end

return Visits
