--!strict
-- Asks the server for the part the player works toward. The player's "PartGoal" attribute says which it is.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local PartGoalAsk = {}

-- Picks a part, or none with "". Returns whether it worked. It waits for the server's answer.
function PartGoalAsk.set(id: string): boolean
	local ask = ReplicatedStorage:WaitForChild("SetPartGoal", math.huge)
	if not ask or not ask:IsA("RemoteFunction") then
		return false
	end
	local sent, worked = pcall(function()
		return ask:InvokeServer(id)
	end)
	return sent and worked == true
end

return PartGoalAsk
