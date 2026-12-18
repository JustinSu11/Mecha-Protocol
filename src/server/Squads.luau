--!strict
-- Knows which squad every player on this server is in.
local Players = game:GetService("Players")
local SquadRoster = require(script.Parent.SquadRoster)

local Squads = {}

local roster: SquadRoster.Roster<Player> = SquadRoster.new(1)

-- Call before anyone gets a mech.
function Squads.start(size: number)
	roster = SquadRoster.new(size)
	Players.PlayerAdded:Connect(Squads.of)
	for _, player in Players:GetPlayers() do
		Squads.of(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		SquadRoster.leave(roster, player)
	end)
end

function Squads.of(player: Player): number
	return SquadRoster.join(roster, player)
end

function Squads.count(): number
	return SquadRoster.count(roster)
end

-- The names of the player's squadmates, such as "Dana, Lee".
function Squads.mates(player: Player): string
	local names: { string } = {}
	local squad = roster.squadOf[player]
	for other, theirs in roster.squadOf do
		if theirs == squad and other ~= player then
			table.insert(names, other.DisplayName)
		end
	end
	table.sort(names)
	return table.concat(names, ", ")
end

return Squads
