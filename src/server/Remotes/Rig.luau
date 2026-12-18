--!strict
-- Getting into a mech at the rig, and leaving it again.
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Docks = require(script.Parent.Parent.Docks)

local Rig = {}

function Rig.start()
	ProximityPromptService.PromptTriggered:Connect(function(prompt, player)
		-- Docks checks that the rig belongs to this player.
		if prompt.Name == "PilotPrompt" then
			Docks.plugIn(player, prompt)
		end
	end)
	local leave = Instance.new("RemoteEvent")
	leave.Name = "LeaveMech"
	leave.Parent = ReplicatedStorage
	-- Only does something while the player is piloting, so it can't be spammed.
	leave.OnServerEvent:Connect(function(player: Player)
		Docks.unplug(player)
	end)
end

return Rig
