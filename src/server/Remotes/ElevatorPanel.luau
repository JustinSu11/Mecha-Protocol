--!strict
-- Picking a level in the elevator.
local ProximityPromptService = game:GetService("ProximityPromptService")
local Elevator = require(script.Parent.Parent.Elevator)

local ElevatorPanel = {}

function ElevatorPanel.start()
	ProximityPromptService.PromptTriggered:Connect(function(prompt, player)
		local level = prompt:GetAttribute("Level")
		-- Elevator checks that the player stands in the cab and that no ride is running.
		if prompt.Name == "ElevatorPrompt" and typeof(level) == "string" then
			Elevator.ride(player, level)
		end
	end)
end

return ElevatorPanel
