--!strict
-- Keeps the elevator's two labels clear of the HUD timer and the menu. The server sets how high each one is.
local ProximityPromptService = game:GetService("ProximityPromptService")

local ElevatorLabels = {}

-- How far the labels move right, in pixels, while the screen is upright and the menu is close to them.
local ASIDE = 64

function ElevatorLabels.start()
	local camera = assert(workspace.CurrentCamera, "There is no camera to place the elevator labels for")
	local shown: { [ProximityPrompt]: true } = {}
	local function place(prompt: ProximityPrompt)
		local size = camera.ViewportSize
		local aside = if size.Y > size.X then ASIDE else 0
		prompt.UIOffset = Vector2.new(aside, prompt.UIOffset.Y)
	end
	ProximityPromptService.PromptShown:Connect(function(prompt)
		if prompt.Name == "ElevatorPrompt" then
			shown[prompt] = true
			place(prompt)
		end
	end)
	ProximityPromptService.PromptHidden:Connect(function(prompt)
		shown[prompt] = nil
	end)
	camera:GetPropertyChangedSignal("ViewportSize"):Connect(function()
		for prompt in shown do
			place(prompt)
		end
	end)
end

return ElevatorLabels
