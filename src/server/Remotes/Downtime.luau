--!strict
-- A player whose mech was destroyed asks to watch the rest of the match, to go practice or to stay in the hangar.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Downtime = require(script.Parent.Parent.Downtime)
local Funnels = require(script.Parent.Parent.Funnels)

local DowntimeRemote = {}

local SHORTEST_GAP = 1

function DowntimeRemote.start()
	local ask = Instance.new("RemoteEvent")
	ask.Name = "Downtime"
	ask.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	ask.OnServerEvent:Connect(function(player: Player, what: unknown)
		local now = os.clock()
		if now - (last[player] or 0) < SHORTEST_GAP then
			return
		end
		last[player] = now
		if what == "Watch" then
			Funnels.afterDeath(player, "Watch")
			Downtime.watch(player)
		elseif what == "Practice" then
			Funnels.afterDeath(player, "Practice")
			Downtime.practice(player)
		elseif what == "Hangar" then
			-- They are there already.
			Funnels.afterDeath(player, "Hangar")
		end
	end)
end

return DowntimeRemote
