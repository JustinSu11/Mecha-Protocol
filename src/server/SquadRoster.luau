--!strict
-- Pure rules for who is in which squad. Players fill open squads and stay together until they leave.
local SquadRoster = {}

-- `squadOf` maps each player to the number of their squad.
export type Roster<Player> = { size: number, squadOf: { [Player]: number } }

local function counts<Player>(roster: Roster<Player>): { [number]: number }
	local members: { [number]: number } = {}
	for _, squad in roster.squadOf do
		members[squad] = (members[squad] or 0) + 1
	end
	return members
end

-- Puts a player in the fullest squad with room, or in a new one. Returns the squad's number.
-- `seats` is how many travel here together, and `partners` are those of them who are here already. The first to arrive
-- looks for a squad with room for all of them, and the others join that squad.
function SquadRoster.join<Player>(
	roster: Roster<Player>,
	player: Player,
	seats: number?,
	partners: { Player }?
): number
	local current = roster.squadOf[player]
	if current then
		return current
	end
	local members = counts(roster)
	for _, partner in partners or {} do
		local squad = roster.squadOf[partner]
		if squad and members[squad] < roster.size then
			roster.squadOf[player] = squad
			return squad
		end
	end
	local needed = math.clamp(seats or 1, 1, roster.size)
	local best, most = 0, 0
	for squad, count in members do
		if count + needed <= roster.size and (count > most or (count == most and squad < best)) then
			best, most = squad, count
		end
	end
	if best == 0 then
		best = 1
		while members[best] do
			best += 1
		end
	end
	roster.squadOf[player] = best
	return best
end

-- Splits players who travel together into parties of at most `size`, for a level with that squad size.
-- Squads stay whole if they fit.
function SquadRoster.parties<Player>(roster: Roster<Player>, riders: { Player }, size: number): { { Player } }
	local groups: { { Player } } = {}
	local open: { [number]: { Player } } = {}
	for _, rider in riders do
		local squad = roster.squadOf[rider] or 0
		local group = open[squad]
		if not group or #group >= size then
			group = {}
			open[squad] = group
			table.insert(groups, group)
		end
		table.insert(group, rider)
	end
	table.sort(groups, function(a: { Player }, b: { Player })
		return #a > #b
	end)
	local parties: { { Player } } = {}
	for _, group in groups do
		local home: { Player }? = nil
		for _, party in parties do
			if not home and #party + #group <= size then
				home = party
			end
		end
		if home then
			table.move(group, 1, #group, #home + 1, home)
		else
			table.insert(parties, group)
		end
	end
	return parties
end

function SquadRoster.leave<Player>(roster: Roster<Player>, player: Player)
	roster.squadOf[player] = nil
end

function SquadRoster.count<Player>(roster: Roster<Player>): number
	local total = 0
	for _ in counts(roster) do
		total += 1
	end
	return total
end

return SquadRoster
