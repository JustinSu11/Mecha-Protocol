--!strict
-- A pilot puts up or takes down their "Looking for squad" sign, teams up with someone who has one, or stays in Solo
-- when a ride to Duo is about to start.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Funnels = require(script.Parent.Parent.Funnels)
local SquadFinder = require(script.Parent.Parent.SquadFinder)

local SquadSign = {}

-- Seconds between two requests to put up a sign or team up. Taking it down and staying always work.
local SHORTEST_GAP = 0.3

function SquadSign.start()
	SquadFinder.start()
	local ask = Instance.new("RemoteFunction")
	ask.Name = "SquadSign"
	ask.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)

	-- Returns whether it worked, and a problem to show if it didn't. `id` only counts for a join.
	ask.OnServerInvoke = function(player: Player, action: unknown, id: unknown): (boolean, string?)
		if action == "stop" then
			SquadFinder.stop(player)
			return true, nil
		elseif action == "stay" then
			SquadFinder.stay(player)
			return true, nil
		end
		local now = os.clock()
		if now - (last[player] or -math.huge) < SHORTEST_GAP then
			return false, "Please wait a moment"
		end
		last[player] = now
		if action == "look" then
			local worked, problem = SquadFinder.look(player)
			if worked then
				Funnels.squad(player, "Sign up")
			end
			return worked, problem
		elseif action == "join" then
			-- Players of a Studio test have negative IDs.
			if type(id) ~= "number" or id % 1 ~= 0 or math.abs(id) >= 2 ^ 53 then
				return false, "That isn't a request"
			end
			local host = Players:GetPlayerByUserId(id)
			if not host or host == player then
				return false, "That pilot is gone"
			end
			local worked, problem = SquadFinder.join(player, host)
			if worked then
				Funnels.squad(player, "Teamed up")
				Funnels.squad(host, "Teamed up")
			end
			return worked, problem
		end
		return false, "That isn't a request"
	end
end

return SquadSign
