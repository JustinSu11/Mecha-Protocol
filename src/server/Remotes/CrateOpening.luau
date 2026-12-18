--!strict
-- A player asks to open one of their crates. The server rolls what is inside.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Docks = require(script.Parent.Parent.Docks)
local PlayerData = require(script.Parent.Parent.PlayerData)

local CrateOpening = {}

local SHORTEST_GAP = 0.3

function CrateOpening.start()
	local open = Instance.new("RemoteFunction")
	open.Name = "OpenCrate"
	open.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	-- Returns the parts that were inside, with the main one first, or nothing if no crate was opened.
	open.OnServerInvoke = function(player: Player, id: unknown, choice: unknown): { string }?
		local now = os.clock()
		if now - (last[player] or 0) < SHORTEST_GAP then
			return nil
		end
		last[player] = now
		if type(id) ~= "string" or type(choice) ~= "string" or not Docks.isDocked(player) then
			return nil
		end
		return PlayerData.openCrate(player, id, choice)
	end
end

return CrateOpening
