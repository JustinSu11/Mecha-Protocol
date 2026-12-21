--!strict
-- The Roblox accounts of the people who make the game. Only the server checks this list.
local Admins = {}

-- Justin asked on 2026-12-21 for the tester kit and an admin panel in the live game, for him and Danny.
local ids: { [number]: string } = {
	[238398814] = "Justin (Conbano01)",
	[7821872420] = "Danny (GummyChamp7)",
}

function Admins.isAdmin(userId: number): boolean
	return ids[userId] ~= nil
end

return Admins
