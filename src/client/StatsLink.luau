--!strict
-- Talks to the server about pilots' statistics, and lets other screens open one pilot's page in the Stats window.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local StatsLink = {}

-- The server turns down requests closer together than 0.3 seconds. A little more, because one can travel faster than
-- the one before it.
local GAP = 0.45
local TRY_AGAIN = "Stats can't be reached right now. Try again in a minute."

-- Whether the Stats window could open now: on foot, with the mech docked and no fight going on. StatsScreen sets it.
StatsLink.canOpen = false

local wanted = Instance.new("BindableEvent")
-- Fires with a user ID when another screen wants to show that pilot.
StatsLink.wanted = wanted.Event

local last = -math.huge
local isBusy = false

-- Opens a pilot's page.
function StatsLink.see(id: number)
	wanted:Fire(id)
end

-- Asks the server and waits for it. Returns whether it worked, then the answer or a problem to show. See
-- Remotes/Stats for the requests.
function StatsLink.ask(action: string, id: number?): (boolean, unknown)
	while isBusy do
		task.wait()
	end
	isBusy = true
	local wait = last + GAP - os.clock()
	if wait > 0 then
		task.wait(wait)
	end
	local sent, worked, answer = pcall(function(): (boolean, unknown)
		local remote = ReplicatedStorage:WaitForChild("Stats", 30)
		assert(remote and remote:IsA("RemoteFunction"), "The server has no stats")
		return remote:InvokeServer(action, id)
	end)
	last = os.clock()
	isBusy = false
	if not sent then
		return false, TRY_AGAIN
	end
	return worked == true, answer
end

return StatsLink
