--!strict
-- A client says the player opened a screen, so the funnels and the player's path through the game can count it.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TrackingPlan = require(ReplicatedStorage.Shared.TrackingPlan)
local Funnels = require(script.Parent.Parent.Funnels)

local Track = {}

-- Nobody opens screens faster than this, so anything faster is dropped.
local SHORTEST_GAP = 0.5

function Track.start()
	local opened = Instance.new("RemoteEvent")
	opened.Name = "ScreenOpened"
	opened.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	opened.OnServerEvent:Connect(function(player: Player, name: unknown)
		local now = os.clock()
		if
			type(name) ~= "string"
			or not table.find(TrackingPlan.screens, name)
			or now - (last[player] or 0) < SHORTEST_GAP
		then
			return
		end
		last[player] = now
		Funnels.screen(player, name)
	end)
end

return Track
