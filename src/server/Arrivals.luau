--!strict
-- Brings everyone who comes to a match's own server into their mech and into the queue of this server, while their
-- loading screen is up. See "Getting there" in docs/DESIGN.md. Match takes them from there.
local Players = game:GetService("Players")
local MatchFinder = require(script.Parent.MatchFinder)
local MatchServers = require(script.Parent.MatchServers)
local Muster = require(script.Parent.Muster)
local PlayerData = require(script.Parent.PlayerData)
local Queue = require(script.Parent.Queue)
local Squads = require(script.Parent.Squads)

local Arrivals = {}

-- Seconds to wait for the others once the first player is ready.
Arrivals.PATIENCE = 8
-- Someone who isn't in their mech this long after their save came never gets there.
local SEAT_WITHIN, SEAT_AGAIN_AFTER = 30, 0.25
-- The longest wait since the press on FIGHT that a player's own data can claim, in seconds.
local LONGEST_WAIT = 120

-- `party` is how many came together. `wasSent` is whether they were sent to this match, not after a friend.
type Arrival = { since: number, party: number, wasSent: boolean, readyAt: number? }

local arrivals: { [Player]: Arrival } = {}
-- The user ids of everyone who was here.
local came: { [number]: boolean } = {}

-- The teleport data comes through the player's device, so all of it can be faked. It never gives more than a place a few
-- seconds earlier in the queue.
local function read(player: Player): Arrival
	local now = os.time()
	local data: unknown = player:GetJoinData().TeleportData
	local fields = (if type(data) == "table" then data else {}) :: { [string]: unknown }
	local since, party = fields.since, fields.party
	return {
		since = if type(since) == "number" and since == since
			then math.clamp(since // 1, now - LONGEST_WAIT, now)
			else now,
		party = if type(party) == "table" then math.clamp(#(party :: { unknown }), 1, Squads.size()) else 1,
		wasSent = fields.match == MatchServers.match(),
		readyAt = nil,
	}
end

-- For someone who isn't going into the match: the hangar shows, and they move back to a hangar server.
function Arrivals.dismiss(player: Player, why: string?)
	arrivals[player] = nil
	Queue.leave(player, why)
	player:SetAttribute("Arriving", nil)
	MatchFinder.home(player)
end

-- For someone who came too late for this match: they wait for another one, with the time they have waited already.
function Arrivals.requeue(player: Player, why: string)
	local arrival = arrivals[player]
	if not arrival or not arrival.wasSent then
		Arrivals.dismiss(player, why)
		return
	end
	arrivals[player] = nil
	Queue.put(player, "Everywhere", arrival.since, why)
	player:SetAttribute("Arriving", nil)
end

local function arrive(player: Player)
	came[player.UserId] = true
	local arrival = read(player)
	arrivals[player] = arrival
	if not PlayerData.wait(player) then
		return
	end
	local since = os.clock()
	while player.Parent do
		local why = Queue.refusal(player)
		if why then
			Arrivals.dismiss(player, why)
			return
		elseif Muster.seat(player) then
			arrival.readyAt = os.clock()
			Queue.put(player, "Here", arrival.since)
			return
		elseif os.clock() - since >= SEAT_WITHIN then
			Arrivals.dismiss(player, "You couldn't get into your mech")
			return
		end
		task.wait(SEAT_AGAIN_AFTER)
	end
end

-- Whether everyone the match was made for came, and nobody who came is still on the way into their mech.
function Arrivals.isComplete(): boolean
	local squads = MatchServers.expected()
	for _, users in squads do
		for _, user in users do
			if not came[user] then
				return false
			end
		end
	end
	for _, arrival in arrivals do
		if not arrival.readyAt then
			return false
		end
	end
	-- Without the plan nobody knows who else is on the way.
	return #squads > 0
end

-- Whether a squad that comes late goes up now: once everyone who came together is ready, or some time after the first.
function Arrivals.isSquadReady(players: { Player }): boolean
	local first, party = math.huge, 1
	for _, player in players do
		local arrival = arrivals[player]
		if arrival then
			first = math.min(first, arrival.readyAt or math.huge)
			party = math.max(party, arrival.party)
		end
	end
	return #players >= party or os.clock() - first >= Arrivals.PATIENCE
end

-- Call on a match's server, once its queue is open.
function Arrivals.start()
	Players.PlayerRemoving:Connect(function(player: Player)
		arrivals[player] = nil
	end)
	Players.PlayerAdded:Connect(arrive)
	for _, player in Players:GetPlayers() do
		task.spawn(arrive, player)
	end
end

return Arrivals
