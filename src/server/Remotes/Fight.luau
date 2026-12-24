--!strict
-- The FIGHT button: a player queues for the next match, or leaves the queue.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Queue = require(script.Parent.Parent.Queue)

local Fight = {}

local SHORTEST_GAP = 0.5

function Fight.start()
	local ask = Instance.new("RemoteFunction")
	ask.Name = "Fight"
	ask.Parent = ReplicatedStorage

	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	-- `true` queues and `false` leaves. Returns whether it worked, and why not.
	ask.OnServerInvoke = function(player: Player, join: unknown): (boolean, string?)
		if type(join) ~= "boolean" then
			return false, "That isn't an answer"
		end
		local now = os.clock()
		if now - (last[player] or 0) < SHORTEST_GAP then
			return false, "Please try again in a moment"
		end
		last[player] = now
		if not join then
			Queue.leave(player)
			return true, nil
		end
		return Queue.join(player)
	end
end

return Fight
