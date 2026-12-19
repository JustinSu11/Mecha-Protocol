--!strict
-- A player asks their mech to switch between walking and skating.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Skate = {}

local SHORTEST_GAP = 0.2

-- `mechOf` says which mech a player is piloting.
function Skate.start(mechOf: (Player) -> Model?)
	local ask = Instance.new("RemoteEvent")
	ask.Name = "Skate"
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
			-- Without skating legs this changes nothing. See `MechDrive.isSkating`.
			mech:SetAttribute("Skating", mech:GetAttribute("Skating") ~= true)
		end
	end)
end

return Skate
