--!strict
-- Pure rules for who is in which squad. Players fill open squads and stay together until they leave.
local SquadRoster = {}

-- `squadOf` maps each player to the number of their squad.
export type Roster<Player> = { size: number, squadOf: { [Player]: number } }

function SquadRoster.new<Player>(size: number): Roster<Player>
	return { size = size, squadOf = {} }
end

local function counts<Player>(roster: Roster<Player>): { [number]: number }
	local members: { [number]: number } = {}
	for _, squad in roster.squadOf do
		members[squad] = (members[squad] or 0) + 1
	end
	return members
end

-- Puts a player in the fullest squad with room, or in a new one. Returns the squad's number.
function SquadRoster.join<Player>(roster: Roster<Player>, player: Player): number
	local current = roster.squadOf[player]
	if current then
		return current
	end
	local members = counts(roster)
	local best, most = 0, 0
	for squad, count in members do
		if count < roster.size and (count > most or (count == most and squad < best)) then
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
