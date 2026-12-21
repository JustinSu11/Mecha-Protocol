--!strict
-- The Roblox accounts of the people who make the game. Only the server checks this list.
local RunService = game:GetService("RunService")

local Admins = {}

-- Justin asked on 2026-12-21 for the tester kit and an admin panel in the live game, for him and Danny.
local ids: { [number]: string } = {
	[238398814] = "Justin (Conbano01)",
	[7821872420] = "Danny (GummyChamp7)",
}

function Admins.isAdmin(userId: number): boolean
	return ids[userId] ~= nil
end

-- Who may open the admin panel: the admins, and in Studio everyone, since only people who make the game test there.
function Admins.mayUsePanel(userId: number): boolean
	return Admins.isAdmin(userId) or RunService:IsStudio()
end

return Admins
