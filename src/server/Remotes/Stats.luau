--!strict
-- The Stats screen asks for the players in this server, or for one pilot's totals and current mech. Everyone may see
-- everyone's, and it is only to look at.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local LookupBudget = require(script.Parent.Parent.LookupBudget)
local PilotFiles = require(script.Parent.Parent.PilotFiles)

local Stats = {}

-- Seconds between two requests.
local SHORTEST_GAP = 0.3
local TRY_AGAIN = "Stats can't be reached right now. Try again in a minute."

local function isUserId(value: number): boolean
	return value % 1 == 0 and value ~= 0 and math.abs(value) < 2 ^ 53
end

function Stats.start()
	local ask = Instance.new("RemoteFunction")
	ask.Name = "Stats"
	ask.Parent = ReplicatedStorage

	local last: { [Player]: number } = {}
	-- Players whose last request is still running.
	local busy: { [Player]: boolean } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
		busy[player] = nil
	end)

	-- Returns whether it worked, then the answer or a problem to show.
	ask.OnServerInvoke = function(player: Player, action: unknown, id: unknown): (boolean, unknown)
		local now = os.clock()
		if busy[player] or now - (last[player] or 0) < SHORTEST_GAP then
			return false, "Please wait a moment"
		end
		last[player] = now
		if action == "here" then
			return true, PilotFiles.here()
		elseif action ~= "pilot" or type(id) ~= "number" or not isUserId(id) then
			return false, "That isn't a request"
		-- The made-up players of a Studio test have negative IDs, and no save to read.
		elseif id < 0 and not Players:GetPlayerByUserId(id) then
			return false, "They left"
		elseif not PilotFiles.knows(id) and not LookupBudget.take(player) then
			return false, "Please wait a moment"
		end
		busy[player] = true
		local ok, answer = pcall(PilotFiles.of, id)
		busy[player] = nil
		if not ok then
			warn(`Stats of {id} for {player.UserId} failed: {answer}`)
			return false, TRY_AGAIN
		elseif not answer then
			return false, "Their stats aren't there yet"
		end
		return true, answer
	end
end

return Stats
