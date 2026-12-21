--!strict
-- Talks to the server about clans, for the clan window and the invite alert. Requests go out one after the other and
-- as far apart as the server wants them, so a quick second tap waits a moment instead of being turned down.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Clans = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Clans"))

local ClanLink = {}

-- Added to the server's waits, because a request can travel faster than the one before it. In seconds.
local MARGIN = 0.15
local TRY_AGAIN = "Clans can't be reached right now. Try again in a minute."

local last: { [string]: number } = {}
local lastAny = -math.huge
local isBusy = false
local invites: { Clans.Invite } = {}

-- Fires when an invite arrives or goes away.
local changed = Instance.new("BindableEvent")
ClanLink.invitesChanged = changed.Event

-- Asks the server and waits for it. Returns whether it worked, then the answer or a problem to show. See
-- Remotes/Clan for the requests.
function ClanLink.ask(action: string, a: unknown?, b: unknown?): (boolean, unknown)
	while isBusy do
		task.wait()
	end
	isBusy = true
	local free = math.max(lastAny + Clans.REQUEST_GAP, (last[action] or -math.huge) + (Clans.REQUEST_WAIT[action] or 0))
	local wait = free + MARGIN - os.clock()
	if wait > 0 then
		task.wait(wait)
	end
	local sent, worked, answer = pcall(function(): (boolean, unknown)
		local remote = ReplicatedStorage:WaitForChild("Clan", 30)
		assert(remote and remote:IsA("RemoteFunction"), "The server has no clans")
		return remote:InvokeServer(action, a, b)
	end)
	lastAny = os.clock()
	last[action] = lastAny
	isBusy = false
	if not sent then
		return false, TRY_AGAIN
	end
	return worked == true, answer
end

-- The invites the player can still answer, the newest first.
function ClanLink.invites(): { Clans.Invite }
	local open: { Clans.Invite } = {}
	for _, invite in invites do
		if invite.expires > workspace:GetServerTimeNow() then
			table.insert(open, invite)
		end
	end
	table.sort(open, function(one: Clans.Invite, other: Clans.Invite)
		return one.expires > other.expires
	end)
	return open
end

-- Replaces the invites with the server's list.
function ClanLink.setInvites(list: { Clans.Invite })
	invites = list
	changed:Fire()
end

-- Joins a clan or turns it down. Returns a problem to show, or nothing if it worked.
function ClanLink.answer(clan: string, accept: boolean): string?
	-- A "no" needs no answer from the server to go away.
	if not accept then
		ClanLink.drop(clan)
	end
	local ok, problem = ClanLink.ask("answer", clan, accept)
	if ok or not accept then
		if ok and accept then
			ClanLink.setInvites({})
		end
		return nil
	end
	return if type(problem) == "string" then problem else TRY_AGAIN
end

function ClanLink.drop(clan: string)
	for at = #invites, 1, -1 do
		if invites[at].clan == clan then
			table.remove(invites, at)
		end
	end
	changed:Fire()
end

function ClanLink.start()
	local event = ReplicatedStorage:WaitForChild("ClanInvite", math.huge)
	if event and event:IsA("RemoteEvent") then
		event.OnClientEvent:Connect(function(invite: Clans.Invite)
			-- A second invite to the same clan only starts its time over.
			ClanLink.drop(invite.clan)
			table.insert(invites, invite)
			changed:Fire()
		end)
	end
end

return ClanLink
