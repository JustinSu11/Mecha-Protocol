--!strict
-- A player calls their train, hops on the one that runs, or hops off.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Party = require(script.Parent.Parent.Party)

local GetawayRemote = {}

local SHORTEST_GAP = 0.5

function GetawayRemote.start()
	local ask = Instance.new("RemoteEvent")
	ask.Name = "GetawayAsk"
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
		if what == "Call" then
			Party.call(player)
		elseif what == "HopOn" then
			Party.hopOn(player)
		elseif what == "HopOff" then
			Party.hopOff(player)
		end
	end)
end

return GetawayRemote
