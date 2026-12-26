--!strict
-- The FIGHT button: a player queues for the next match, or leaves the queue. HANGAR and BACK on a match's own server come
-- here too.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local MatchFinder = require(script.Parent.Parent.MatchFinder)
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
	-- `true` queues, `false` leaves the queue, and "home" goes from a match's own server to a hangar server. Returns
	-- whether it worked, and why not.
	ask.OnServerInvoke = function(player: Player, join: unknown): (boolean, string?)
		if type(join) ~= "boolean" and join ~= "home" then
			return false, "That isn't an answer"
		end
		local now = os.clock()
		if now - (last[player] or 0) < SHORTEST_GAP then
			return false, "Please try again in a moment"
		end
		last[player] = now
		if join == "home" then
			return MatchFinder.home(player)
		elseif join == true then
			return Queue.join(player)
		end
		return MatchFinder.leave(player)
	end
end

return Fight
