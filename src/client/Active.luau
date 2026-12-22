--!strict
-- Tells the server now and then that the player is still doing something. See PlayTime on the server.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Active = {}

local SEND_EVERY = 20
-- A thumbstick that nobody touches still wobbles this much.
local STICK_REST = 0.25

function Active.start()
	local event = ReplicatedStorage:WaitForChild("Active", math.huge)
	if not event or not event:IsA("RemoteEvent") then
		return
	end
	local didSomething = false
	UserInputService.InputBegan:Connect(function()
		didSomething = true
	end)
	UserInputService.InputChanged:Connect(function(input)
		local isStick = input.KeyCode == Enum.KeyCode.Thumbstick1 or input.KeyCode == Enum.KeyCode.Thumbstick2
		if not isStick or input.Position.Magnitude > STICK_REST then
			didSomething = true
		end
	end)
	while true do
		task.wait(SEND_EVERY)
		if didSomething then
			didSomething = false
			event:FireServer()
		end
	end
end

return Active
