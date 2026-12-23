--!strict
-- A player marks the Forbidden part they are chasing with Kingpin Crates, or clears the mark with "".
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Docks = require(script.Parent.Parent.Docks)
local PlayerData = require(script.Parent.Parent.PlayerData)

local ForbiddenMark = {}

local SHORTEST_GAP = 0.3

function ForbiddenMark.start()
	local mark = Instance.new("RemoteFunction")
	mark.Name = "MarkForbidden"
	mark.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	-- Returns whether the mark was set.
	mark.OnServerInvoke = function(player: Player, id: unknown): boolean
		local now = os.clock()
		if type(id) ~= "string" or now - (last[player] or 0) < SHORTEST_GAP or not Docks.isOutOfMatch(player) then
			return false
		end
		last[player] = now
		return PlayerData.markForbidden(player, id)
	end
end

return ForbiddenMark
