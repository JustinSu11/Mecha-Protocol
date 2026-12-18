--!strict
-- A player on foot asks to go to a stop in the hangar, or to their own dock if they name none.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local HangarStops = require(script.Parent.Parent.HangarStops)

local QuickTravel = {}

local SHORTEST_GAP = 1

function QuickTravel.start(yard: Model)
	local ask = Instance.new("RemoteEvent")
	ask.Name = "QuickTravel"
	-- The stops may not be loaded on a player's device, so it gets their names this way.
	ask:SetAttribute("Stops", table.concat(HangarStops.start(yard), "\n"))
	ask.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	ask.OnServerEvent:Connect(function(player: Player, name: unknown)
		local now = os.clock()
		if now - (last[player] or 0) < SHORTEST_GAP then
			return
		end
		last[player] = now
		if name == nil then
			HangarStops.goHome(player)
		elseif type(name) == "string" then
			HangarStops.go(player, name)
		end
	end)
end

return QuickTravel
