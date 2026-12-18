--!strict
-- Sorts mechs by total Power, so new players don't meet mega mechs.
local Brackets = {}

-- `most` is the highest Power a bracket takes. The last one has no ceiling. The numbers are placeholders.
export type Bracket = { name: string, most: number }

local list: { Bracket } = {
	{ name = "Rookie", most = 2500 },
	{ name = "Contender", most = 7500 },
	{ name = "Heavyweight", most = 20000 },
	{ name = "Mega", most = math.huge },
}

-- The lowest bracket a mech can play in.
function Brackets.of(power: number): string
	for _, bracket in list do
		if power <= bracket.most then
			return bracket.name
		end
	end
	return list[#list].name
end

-- The highest Power that may play in a bracket, or nothing if there is no bracket with that name.
function Brackets.limit(name: string): number?
	for _, bracket in list do
		if bracket.name == name then
			return bracket.most
		end
	end
	return nil
end

return Brackets
