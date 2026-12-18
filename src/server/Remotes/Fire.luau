--!strict
-- A player asks to fire at a point. The server owns the cooldowns, the hits and the damage.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Weapons = require(script.Parent.Parent.Weapons)

local Fire = {}

-- The client sends 10 a second while the trigger is held. Anything much faster is dropped.
local SHORTEST_GAP = 0.05
local FARTHEST = 1e5

-- `mechOf` says which mech a player is piloting, so nobody can fire someone else's.
function Fire.start(mechOf: (Player) -> Model?)
	local ask = Instance.new("RemoteEvent")
	ask.Name = "Fire"
	ask.Parent = ReplicatedStorage
	local shown = Instance.new("UnreliableRemoteEvent")
	shown.Name = "Shots"
	shown.Parent = ReplicatedStorage

	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	ask.OnServerEvent:Connect(function(player: Player, target: unknown)
		local now = os.clock()
		if now - (last[player] or 0) < SHORTEST_GAP then
			return
		end
		last[player] = now
		-- This comparison is also false for a target that isn't a number.
		if typeof(target) ~= "Vector3" or not (target.Magnitude < FARTHEST) then
			return
		end
		local mech = mechOf(player)
		if not mech then
			return
		end
		local shots = Weapons.fire(mech, target)
		if #shots > 0 then
			shown:FireAllClients(shots)
		end
	end)
end

return Fire
