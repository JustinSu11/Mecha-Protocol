--!strict
-- The two teams of a Teams match. Justin chose this mode on 2027-01-02, in place of Duo and Trio, so that friends fight
-- side by side.
local Teams = {}

-- What a mech's Squad attribute is during a match. Squads of players count up from 1 and those of bots from 1000, so
-- these never meet.
Teams.IDS = { 2001, 2002 }
-- In Solo everyone is on a side of their own, counted up from here.
Teams.ALONE = 3000
-- The most friends that are kept together beyond their own squad: half of a match with the fewest mechs. Claude's choice.
Teams.MOST_FRIENDS = 8

-- What someone who is on neither team reads, such as a spectator.
function Teams.name(team: number): string
	return `Team {table.find(Teams.IDS, team) or "?"}`
end

function Teams.other(team: number): number
	return if team == Teams.IDS[1] then Teams.IDS[2] else Teams.IDS[1]
end

-- Gives everyone a team. A squad is never split, and friends get the same team while there are at most MOST_FRIENDS of
-- them. The biggest groups go first, each to the team with fewer pilots.
function Teams.split<P>(squads: { { P } }, areFriends: ((P, P) -> boolean)?): { [P]: number }
	local isFriend = areFriends or function(_: P, _: P): boolean
		return false
	end
	local function belong(a: { P }, b: { P }): boolean
		for _, one in a do
			for _, other in b do
				if isFriend(one, other) then
					return true
				end
			end
		end
		return false
	end
	local groups: { { P } } = {}
	for _, squad in squads do
		local group = table.clone(squad)
		for index = #groups, 1, -1 do
			local other = groups[index]
			if #group + #other <= Teams.MOST_FRIENDS and belong(group, other) then
				table.move(other, 1, #other, #group + 1, group)
				table.remove(groups, index)
			end
		end
		table.insert(groups, group)
	end
	table.sort(groups, function(a: { P }, b: { P })
		return #a > #b
	end)
	local teamOf: { [P]: number } = {}
	local first, second = 0, 0
	for _, group in groups do
		local isFirst = first <= second
		for _, player in group do
			teamOf[player] = Teams.IDS[if isFirst then 1 else 2]
		end
		if isFirst then
			first += #group
		else
			second += #group
		end
	end
	return teamOf
end

local function sizes<P>(teamOf: { [P]: number }): (number, number)
	local first, second = 0, 0
	for _, team in teamOf do
		if team == Teams.IDS[1] then
			first += 1
		else
			second += 1
		end
	end
	return first, second
end

-- How many more pilots one team has than the other.
function Teams.gap<P>(teamOf: { [P]: number }): number
	local first, second = sizes(teamOf)
	return math.abs(first - second)
end

-- The team of each of `count` bots, which even out the two teams.
function Teams.fill<P>(teamOf: { [P]: number }, count: number): { number }
	local first, second = sizes(teamOf)
	local teams: { number } = {}
	for index = 1, count do
		if first <= second then
			first += 1
			teams[index] = Teams.IDS[1]
		else
			second += 1
			teams[index] = Teams.IDS[2]
		end
	end
	return teams
end

return Teams
