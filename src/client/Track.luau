--!strict
-- Tells the server which screen the player opened, for the game's analytics. Names come from TrackingPlan.screens.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Track = {}

function Track.screen(name: string)
	task.spawn(function()
		local remote = ReplicatedStorage:WaitForChild("ScreenOpened", 30)
		if remote and remote:IsA("RemoteEvent") then
			remote:FireServer(name)
		end
	end)
end

return Track
