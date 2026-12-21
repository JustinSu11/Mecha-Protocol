--!strict
-- A player picks which of their titles to wear over their head, or "" for the one shown by default. The server checks
-- they have it.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local PlayerData = require(script.Parent.Parent.PlayerData)

local WearTitle = {}

-- Picks closer together than this, in seconds, are ignored.
local SHORTEST_GAP = 0.5
-- Longer than any title's id.
local LONGEST_ID = 40

function WearTitle.start()
	local ask = Instance.new("RemoteEvent")
	ask.Name = "WearTitle"
	ask.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	ask.OnServerEvent:Connect(function(player: Player, id: unknown)
		if typeof(id) ~= "string" or #id > LONGEST_ID then
			return
		end
		local now = os.clock()
		if now - (last[player] or 0) < SHORTEST_GAP then
			return
		end
		last[player] = now
		PlayerData.wearTitle(player, id)
	end)
end

return WearTitle
