--!strict
-- Who wins when a match ends. No Roblox objects, so Lune can test it.
local Standings = {}

-- `survivors` are the squads that still have a working mech. A destroyed squad can't win.
-- Nobody wins if no squad survived, or if the best squads are tied.
function Standings.winner<Squad>(survivors: { { squad: Squad, score: number } }): Squad?
	local best: { squad: Squad, score: number }? = nil
	local tied = false
	for _, entry in survivors do
		if not best or entry.score > best.score then
			best = entry
			tied = false
		elseif entry.score == best.score then
			tied = true
		end
	end
	return if best and not tied then best.squad else nil
end

return Standings
