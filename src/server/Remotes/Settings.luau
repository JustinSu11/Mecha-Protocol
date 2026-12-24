--!strict
-- A player saves their settings. They send all of them, and the server keeps what is valid.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Settings = require(ReplicatedStorage.Shared.Settings)
local PlayerData = require(script.Parent.Parent.PlayerData)

local SaveSettings = {}

-- Changes closer together than this, in seconds, are ignored. A player's device waits longer between two.
local SHORTEST_GAP = 0.5

function SaveSettings.start()
	local ask = Instance.new("RemoteEvent")
	ask.Name = "SaveSettings"
	ask.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	ask.OnServerEvent:Connect(function(player: Player, raw: unknown)
		local now = os.clock()
		if now - (last[player] or 0) < SHORTEST_GAP or type(raw) ~= "table" then
			return
		end
		last[player] = now
		PlayerData.saveSettings(player, Settings.read(raw))
	end)
end

return SaveSettings
