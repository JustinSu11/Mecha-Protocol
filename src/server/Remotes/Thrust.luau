--!strict
-- A pilot tells the server when their thrusters fire, so every player sees it: those that push the mech along, and
-- those that lift it.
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
	-- When each player last turned either kind on. The two can start at the same moment.
	local last: { [boolean]: { [Player]: number } } = { [true] = {}, [false] = {} }
	Players.PlayerRemoving:Connect(function(player)
		last[true][player], last[false][player] = nil, nil
	end)
	ask.OnServerEvent:Connect(function(player: Player, on: unknown, lifts: unknown)
		if typeof(on) ~= "boolean" or typeof(lifts) ~= "boolean" then
			return
		end
		local now = os.clock()
		if on and now - (last[lifts][player] or 0) < SHORTEST_GAP then
			return
		end
		last[lifts][player] = now
		local mech = mechOf(player)
		if mech then
			mech:SetAttribute(if lifts then "Lifting" else "Thrusting", on or nil)
		end
	end)
end

return Thrust
