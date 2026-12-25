--!strict
-- A pilot tells the server when their thrusters fire, so every player sees it: those that push the mech along, and
-- those that lift it.
-- Looks only: the server never uses it for movement, speed or damage.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Thrust = {}

-- More changes than this in a second are ignored. That they all go out always counts, so flames never stay on.
local MOST = 20
-- What each part of the way may be. The first goes to the mech's right, the second up and the third to its back.
local SIDES = { [-1] = true, [0] = true, [1] = true }

-- `mechOf` says which mech a player is piloting.
function Thrust.start(mechOf: (Player) -> Model?)
	local ask = Instance.new("RemoteEvent")
	ask.Name = "Thrust"
	ask.Parent = ReplicatedStorage
	-- Since when each player's changes count toward `MOST`, and how many there were.
	local counted: { [Player]: { since: number, changes: number } } = {}
	Players.PlayerRemoving:Connect(function(player)
		counted[player] = nil
	end)
	ask.OnServerEvent:Connect(function(player: Player, way: unknown)
		if typeof(way) ~= "Vector3" or not SIDES[way.X] or not SIDES[way.Y] or not SIDES[way.Z] then
			return
		end
		local now, count = os.clock(), counted[player]
		if not count or now - count.since >= 1 then
			count = { since = now, changes = 0 }
			counted[player] = count
		end
		count.changes += 1
		if count.changes > MOST and way ~= Vector3.zero then
			return
		end
		local mech = mechOf(player)
		if mech then
			local along = Vector3.new(way.X, 0, way.Z)
			mech:SetAttribute("Thrusting", if along == Vector3.zero then nil else along)
			mech:SetAttribute("Lifting", way.Y == 1 or nil)
		end
	end)
end

return Thrust
