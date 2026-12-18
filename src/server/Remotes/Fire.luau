--!strict
-- A player asks to fire at a point. The server owns the cooldowns, the hits and the damage.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Weapons = require(script.Parent.Parent.Weapons)

local Fire = {}

-- The client sends 10 a second while the trigger is held. Anything much faster is dropped.
local SHORTEST_GAP = 0.05
local FARTHEST = 1e5
-- Roblox drops an unreliable message that is too big, so a mech with many guns sends several.
local SHOTS_PER_MESSAGE = 10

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
	ask.OnServerEvent:Connect(function(player: Player, target: unknown, press: unknown)
		local now = os.clock()
		if now - (last[player] or 0) < SHORTEST_GAP then
			return
		end
		last[player] = now
		-- This comparison is also false for a target that isn't a number.
		if typeof(target) ~= "Vector3" or not (target.Magnitude < FARTHEST) then
			return
		end
		-- It only tells one press from the next. Not a number is the one number that differs from itself.
		if type(press) ~= "number" or press ~= press then
			return
		end
		local mech = mechOf(player)
		if not mech then
			return
		end
		local shots = Weapons.fire(mech, target, press)
		for first = 1, #shots, SHOTS_PER_MESSAGE do
			local final = math.min(first + SHOTS_PER_MESSAGE - 1, #shots)
			shown:FireAllClients(table.move(shots, first, final, 1, {}))
		end
	end)
end

return Fire
