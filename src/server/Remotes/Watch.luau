--!strict
-- A spectator asks to watch another mech, or to take the headset off.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Spectators = require(script.Parent.Parent.Spectators)

local Watch = {}

local SHORTEST_GAP = 0.1

function Watch.start()
	local ask = Instance.new("RemoteEvent")
	ask.Name = "Watch"
	ask.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	ask.OnServerEvent:Connect(function(player: Player, step: unknown)
		local now = os.clock()
		if now - (last[player] or 0) < SHORTEST_GAP then
			return
		end
		last[player] = now
		if step == 0 then
			Spectators.leave(player)
		elseif step == 1 then
			Spectators.switch(player, 1)
		elseif step == -1 then
			Spectators.switch(player, -1)
		end
	end)
end

return Watch
