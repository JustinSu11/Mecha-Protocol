--!strict
-- A new player asks to skip their first fight.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local FirstFight = require(script.Parent.Parent.FirstFight)

local SkipFirstFight = {}

function SkipFirstFight.start()
	local ask = Instance.new("RemoteEvent")
	ask.Name = "SkipFirstFight"
	ask.Parent = ReplicatedStorage
	-- Only does something during the player's own first fight, so it can't be spammed.
	ask.OnServerEvent:Connect(function(player: Player)
		FirstFight.skip(player)
	end)
end

return SkipFirstFight
