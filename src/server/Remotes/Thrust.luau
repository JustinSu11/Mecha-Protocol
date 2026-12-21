--!strict
-- A pilot tells the server when they hold or let go of the boost key, so every player sees the mech's thrusters fire.
-- Looks only: the server never uses it for movement, speed or damage.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Thrust = {}

-- Turning thrusters on more often than this, in seconds, is ignored. Letting go always counts, so flames never stay on.
local SHORTEST_GAP = 0.05

-- `mechOf` says which mech a player is piloting.
function Thrust.start(mechOf: (Player) -> Model?)
	local ask = Instance.new("RemoteEvent")
	ask.Name = "Thrust"
	ask.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	ask.OnServerEvent:Connect(function(player: Player, on: unknown)
		if typeof(on) ~= "boolean" then
			return
		end
		local now = os.clock()
		if on and now - (last[player] or 0) < SHORTEST_GAP then
			return
		end
		last[player] = now
		local mech = mechOf(player)
		if mech then
			mech:SetAttribute("Thrusting", on or nil)
		end
	end)
end

return Thrust
