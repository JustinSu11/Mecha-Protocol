--!strict
-- The FIGHT button: a player picks a mode, queues for the next match, or leaves the queue. HANGAR and BACK on a match's
-- own server come here too.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local GameConfig = require(ReplicatedStorage.Shared.GameConfig)
local MatchFinder = require(script.Parent.Parent.MatchFinder)
local Queue = require(script.Parent.Parent.Queue)

local Fight = {}

local SHORTEST_GAP = 0.5
-- A mode has a gap of its own, so FIGHT works right after a pick.
local SHORTEST_PICK = 0.1

function Fight.start()
	local ask = Instance.new("RemoteFunction")
	ask.Name = "Fight"
	ask.Parent = ReplicatedStorage

	local last: { [Player]: number } = {}
	local lastPick: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player], lastPick[player] = nil, nil
	end)
	-- `true` queues, `false` leaves the queue, the name of a mode picks it, and "home" goes from a match's own server to
	-- a hangar server. Returns whether it worked, and why not.
	ask.OnServerInvoke = function(player: Player, join: unknown): (boolean, string?)
		local mode = if type(join) == "string" and GameConfig.Levels[join] then join else nil
		if type(join) ~= "boolean" and join ~= "home" and not mode then
			return false, "That isn't an answer"
		end
		local now = os.clock()
		local times, gap = if mode then lastPick else last, if mode then SHORTEST_PICK else SHORTEST_GAP
		if now - (times[player] or 0) < gap then
			return false, "Please try again in a moment"
		end
		times[player] = now
		if mode then
			return Queue.pick(player, mode)
		elseif join == "home" then
			return MatchFinder.home(player)
		elseif join == true then
			return Queue.join(player)
		end
		return MatchFinder.leave(player)
	end
end

return Fight
