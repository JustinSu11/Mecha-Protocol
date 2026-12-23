--!strict
-- A player picks which of their mech looks to wear, or "" for none. The server checks they have it, and a mech that
-- waits in its dock changes at once.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Docks = require(script.Parent.Parent.Docks)
local LookLoans = require(script.Parent.Parent.LookLoans)
local PlayerData = require(script.Parent.Parent.PlayerData)

local WearLook = {}

-- Picks closer together than this, in seconds, are ignored, because each one builds the mech again.
local SHORTEST_GAP = 1
-- Longer than any look's id.
local LONGEST_ID = 40

function WearLook.start()
	local ask = Instance.new("RemoteEvent")
	ask.Name = "WearLook"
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
		if not PlayerData.wearLook(player, id) then
			return
		end
		-- Their own pick wins over a look that someone lent them.
		LookLoans.finish(player)
		if Docks.isDocked(player) then
			Docks.dock(player)
		end
	end)
end

return WearLook
