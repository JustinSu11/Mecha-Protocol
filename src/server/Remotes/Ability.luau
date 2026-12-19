--!strict
-- A player asks their mech to use its ability part. The server decides whether it has one and whether it is ready.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Abilities = require(script.Parent.Parent.Abilities)
local Docks = require(script.Parent.Parent.Docks)

local Ability = {}

local SHORTEST_GAP = 0.2

function Ability.start()
	local ask = Instance.new("RemoteEvent")
	ask.Name = "Ability"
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
			Abilities.use(mech)
		end
	end)
end

return Ability
