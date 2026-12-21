--!strict
-- A player changes which emote sits where on their wheel. The server checks that the order names every emote once.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Emotes = require(ReplicatedStorage.Shared.Emotes)
local PlayerData = require(script.Parent.Parent.PlayerData)

local OrderEmotes = {}

-- Changes closer together than this, in seconds, are ignored. The screen waits longer between two.
local SHORTEST_GAP = 0.5

function OrderEmotes.start()
	local ask = Instance.new("RemoteEvent")
	ask.Name = "OrderEmotes"
	ask.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	ask.OnServerEvent:Connect(function(player: Player, raw: unknown)
		local now = os.clock()
		if now - (last[player] or 0) < SHORTEST_GAP then
			return
		end
		last[player] = now
		local ids = Emotes.readOrder(raw)
		if ids then
			PlayerData.orderEmotes(player, ids)
		end
	end)
end

return OrderEmotes
