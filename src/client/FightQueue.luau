--!strict
-- Asks the server to queue for a match, or to leave the queue. The FIGHT button's screen calls it. What it shows comes
-- from the player's `Queued` and `QueueProblem` attributes and from HudText.queued.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FightQueue = {}

-- Whether this is a match's own server, which HANGAR and BACK leave.
function FightQueue.isMatchServer(): boolean
	local state = ReplicatedStorage:FindFirstChild("MatchState")
	return state ~= nil and state:GetAttribute("MatchServer") == true
end

-- Returns whether it worked, and why not. It waits for the server. "home" moves the player and their squad from a
-- match's server to a hangar server, and the name of a mode picks it for the next press.
function FightQueue.ask(join: boolean | string): (boolean, string?)
	local remote = ReplicatedStorage:WaitForChild("Fight", math.huge)
	assert(remote and remote:IsA("RemoteFunction"), "Fight is not a RemoteFunction")
	return remote:InvokeServer(join)
end

return FightQueue
