--!strict
-- Tells the server which screen the player opened, for the game's analytics. Names come from TrackingPlan.screens.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Track = {}

function Track.screen(name: string)
	task.spawn(function()
		local remote = ReplicatedStorage:WaitForChild("ScreenOpened", 30)
		if remote and remote:IsA("RemoteEvent") then
			remote:FireServer(name)
		end
	end)
end

-- Reports what the game is played with: touch, keyboard and mouse, or a gamepad, also when that changes.
function Track.start()
	local remote = ReplicatedStorage:WaitForChild("InputUsed", 30)
	if not remote or not remote:IsA("RemoteEvent") then
		return
	end
	local function report()
		remote:FireServer(UserInputService.PreferredInput.Name)
	end
	report()
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(report)
end

return Track
