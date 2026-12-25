--!strict
-- Talks to the server about outfits. See Remotes/Outfit for the requests.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local OutfitLink = {}

-- The server turns down two outfits closer together than 0.4 seconds. A little more, because one request can travel
-- faster than the one before it.
local GAP = 0.5
local TRY_AGAIN = "That didn't work. Try again in a minute."

local last = -math.huge
local isBusy = false

-- Asks the server and waits for it. Returns whether it worked, then the answer or a problem to show.
function OutfitLink.ask(action: string, value: unknown): (boolean, unknown)
	while isBusy do
		task.wait()
	end
	isBusy = true
	local wait = last + GAP - os.clock()
	if wait > 0 then
		task.wait(wait)
	end
	local sent, worked, answer = pcall(function(): (boolean, unknown)
		local remote = ReplicatedStorage:WaitForChild("Outfit", 30)
		assert(remote and remote:IsA("RemoteFunction"), "The server has no outfits")
		return remote:InvokeServer(action, value)
	end)
	last = os.clock()
	isBusy = false
	if not sent then
		return false, TRY_AGAIN
	end
	return worked == true, if worked then answer else (if type(answer) == "string" then answer else TRY_AGAIN)
end

return OutfitLink
