--!strict
-- A player asks their mech to use its ability part. The server decides whether it has one and whether it is ready.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Abilities = require(script.Parent.Parent.Abilities)

local Ability = {}

local SHORTEST_GAP = 0.2

-- `mechOf` says which mech a player is piloting.
function Ability.start(mechOf: (Player) -> Model?)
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
		local mech = mechOf(player)
		if mech then
			Abilities.use(mech)
		end
	end)
end

return Ability
