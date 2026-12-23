--!strict
-- Mech looks that a player wears for one fight without owning them, such as the outfit of a party they went to. They are
-- gone when the player leaves the server.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Looks = require(ReplicatedStorage.Shared.Looks)

local LookLoans = {}

local loans: { [Player]: Looks.Look } = {}

Players.PlayerRemoving:Connect(function(player)
	loans[player] = nil
end)

function LookLoans.lend(player: Player, look: Looks.Look)
	loans[player] = look
	player:SetAttribute("LookLoan", look.id)
end

function LookLoans.of(player: Player): Looks.Look?
	return loans[player]
end

-- Call after a fight. The next mech in their dock wears their own look again.
function LookLoans.finish(player: Player)
	loans[player] = nil
	player:SetAttribute("LookLoan", nil)
end

return LookLoans
