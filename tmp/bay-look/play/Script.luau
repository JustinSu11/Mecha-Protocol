--!nocheck
-- Test only. Loads the part of the hangar that the test camera looks at.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local look = Instance.new("RemoteFunction")
look.Name = "LightTestLook"
look.OnServerInvoke = function(player, slot)
	local dock = workspace.SoloYard.HangarRing.Docks[string.format("Dock%02d", slot)]
	player.ReplicationFocus = dock.MechSpot
	return true
end
look.Parent = ReplicatedStorage
