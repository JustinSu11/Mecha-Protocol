--!strict
-- A player picks the one part they work toward, or clears it with "". The server checks that Scrap can buy it.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local PlayerData = require(script.Parent.Parent.PlayerData)

local PartGoal = {}

local SHORTEST_GAP = 0.3

function PartGoal.start()
	local set = Instance.new("RemoteFunction")
	set.Name = "SetPartGoal"
	set.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	-- Returns whether the goal was set or cleared.
	set.OnServerInvoke = function(player: Player, id: unknown): boolean
		local now = os.clock()
		if type(id) ~= "string" or now - (last[player] or 0) < SHORTEST_GAP then
			return false
		end
		last[player] = now
		return PlayerData.setPartGoal(player, id)
	end
end

return PartGoal
