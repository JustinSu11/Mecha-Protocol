--!strict
-- A pilot asks to spot the enemy they look at. They say where their camera is and which way it looks. The server decides
-- who is there.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Spotters = require(script.Parent.Parent.Spotters)

local Spot = {}

local SHORTEST_GAP = 0.2
local FARTHEST = 1e5

-- `mechOf` says which mech a player is piloting.
function Spot.start(mechOf: (Player) -> Model?)
	local ask = Instance.new("RemoteEvent")
	ask.Name = "Spot"
	ask.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	ask.OnServerEvent:Connect(function(player: Player, from: unknown, look: unknown)
		local now = os.clock()
		if now - (last[player] or 0) < SHORTEST_GAP then
			return
		end
		last[player] = now
		-- These comparisons are also false for a vector that isn't made of numbers.
		if typeof(from) ~= "Vector3" or not (from.Magnitude < FARTHEST) then
			return
		end
		if typeof(look) ~= "Vector3" or not (look.Magnitude > 0.5 and look.Magnitude < 2) then
			return
		end
		local mech = mechOf(player)
		if mech then
			Spotters.use(mech, from, look.Unit)
		end
	end)
	Spotters.start(mechOf)
end

return Spot
