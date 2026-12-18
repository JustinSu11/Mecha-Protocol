--!strict
-- A player asks to start or stop repairing the mech they pilot.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Docks = require(script.Parent.Parent.Docks)
local Scavenging = require(script.Parent.Parent.Scavenging)

local Mend = {}

local SHORTEST_GAP = 0.2

function Mend.start()
	local ask = Instance.new("RemoteEvent")
	ask.Name = "Repair"
	ask.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	ask.OnServerEvent:Connect(function(player: Player)
		local now = os.clock()
		if now - (last[player] or 0) < SHORTEST_GAP then
			return
		end
		last[player] = now
		local mech = Docks.piloted(player)
		if mech then
			Scavenging.toggleRepair(mech)
		end
	end)
end

return Mend
