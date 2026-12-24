--!strict
-- Asks the server to queue for a match, or to leave the queue. The FIGHT button's screen calls it. What it shows comes
-- from the player's `Queued` and `QueueProblem` attributes and from HudText.queued.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FightQueue = {}

-- Returns whether it worked, and why not. It waits for the server.
function FightQueue.ask(join: boolean): (boolean, string?)
	local remote = ReplicatedStorage:WaitForChild("Fight", math.huge)
	assert(remote and remote:IsA("RemoteFunction"), "Fight is not a RemoteFunction")
	return remote:InvokeServer(join)
end

return FightQueue
