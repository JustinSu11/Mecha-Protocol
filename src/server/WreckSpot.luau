--!strict
-- Keeps the world loading around a wreck that a player still looks at. Roblox loads it around their mech or the one they
-- watch, and around their pilot in the hangar once that mech is gone. The hangar is far from an arena and not loaded then, so
-- Roblox would stop the device until it is.
local Debris = game:GetService("Debris")

local WreckSpot = {}

-- How long the place stays, in seconds. Whoever moves the focus on does it much earlier.
local STAYS_FOR = 20

function WreckSpot.hold(player: Player, place: Vector3)
	local spot = Instance.new("Part")
	spot.Name = "WreckSpot"
	spot.Anchored = true
	spot.CanCollide, spot.CanQuery, spot.CanTouch = false, false, false
	spot.Transparency = 1
	spot.Position = place
	spot.Parent = workspace
	Debris:AddItem(spot, STAYS_FOR)
	player.ReplicationFocus = spot
end

return WreckSpot
