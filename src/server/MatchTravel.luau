--!strict
-- Moves a squad from one server of the game to another, and back. See "Matches on their own servers" in
-- docs/DESIGN.md. The save is stored and given up before anyone moves, and comes back if the move fails. Server boosts
-- go along through a memory store, and the other server counts how long the way took.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TeleportService = game:GetService("TeleportService")
local Maps = require(ReplicatedStorage.Shared.Maps)
local ServerBoost = require(ReplicatedStorage.Shared.ServerBoost)
local MatchServers = require(script.Parent.MatchServers)
local PlayerData = require(script.Parent.PlayerData)
local Queue = require(script.Parent.Queue)
local ServerBoosts = require(script.Parent.ServerBoosts)
local Squads = require(script.Parent.Squads)
local TicketStore = require(script.Parent.TicketStore)
local Tracking = require(script.Parent.Tracking)
local TryDrive = require(script.Parent.TryDrive)

local MatchTravel = {}

-- Time for their screens to save and close the builder and to put up the loading screen.
local SCREENS_FOR = 1.5
-- Roblox's example of a safe teleport: 5 tries, a second apart, and a longer wait after "Flooded".
local TRIES = 5
local AGAIN_AFTER = 1
local FLOODED_AFTER = 15
-- Whoever is still here this long after the first try stays. Justin finds more than 40 seconds too long for a move.
local GIVE_UP_AFTER = 45
-- How old the time a player was sent at may be when they arrive. The margin is for two servers' clocks.
local OLDEST_SENT = 5 * 60
local CLOCKS_APART = 5

-- Another try can't find a game that isn't there, or allow what isn't allowed. A server that is full or has ended can
-- be followed by another one, so those are tried again.
local HOPELESS: { [Enum.TeleportResult]: boolean } = {
	[Enum.TeleportResult.GameNotFound] = true,
	[Enum.TeleportResult.Unauthorized] = true,
}

type Trip = {
	match: string?,
	-- The Roblox place it leads to.
	place: number,
	since: number?,
	way: "Match" | "Hangar",
	-- The mode they play, so the next server knows what they picked.
	mode: string?,
	-- The user ids of everyone who moves together, and who of them teamed up.
	party: { number },
	bonds: { { number } },
	-- Roblox's own options for another try. They lead to the hangar server that the others of the squad got.
	again: TeleportOptions?,
	-- Why Roblox said a player's teleport didn't start.
	failed: { [Player]: Enum.TeleportResult },
}

local moving: { [Player]: Trip } = {}
-- Those a teleport is under way for, so that leaving now means they went.
local sent: { [Player]: boolean } = {}
-- Those who came for a match, with when they were sent, until their lift is up.
local arrived: { [Player]: number } = {}

function MatchTravel.isMoving(player: Player): boolean
	return moving[player] ~= nil
end

local function isOnTrip(player: Player, trip: Trip): boolean
	return moving[player] == trip and player.Parent ~= nil
end

local function onTrip(players: { Player }, trip: Trip): { Player }
	local here = {}
	for _, player in players do
		if isOnTrip(player, trip) then
			table.insert(here, player)
		end
	end
	return here
end

-- Runs `work` for every player at the same time, and returns once all of it is done.
local function together(players: { Player }, work: (Player) -> ())
	local left = #players
	for _, player in players do
		task.spawn(function()
			local ok, problem = pcall(work, player)
			if not ok then
				warn(`Moving {player.UserId} failed: {problem}`)
			end
			left -= 1
		end)
	end
	while left > 0 do
		task.wait(0.1)
	end
end

local function leaveNote(player: Player)
	local ends = ServerBoosts.endsFor(player)
	local boosts: { [string]: number } = {}
	for _, kind in ServerBoost.KINDS do
		boosts[kind] = ends[kind]
	end
	if next(boosts) then
		TicketStore.leaveNote(player.UserId, boosts)
	end
end

local function teleport(players: { Player }, trip: Trip)
	local again = trip.again
	trip.again = nil
	if again then
		TeleportService:TeleportAsync(trip.place, players, again)
		return
	end
	local options = Instance.new("TeleportOptions")
	-- Without a reserved server, Roblox picks a public one.
	if trip.match then
		options.ReservedServerId = trip.match
	end
	options:SetTeleportData({
		party = trip.party,
		bonds = trip.bonds,
		match = trip.match,
		from = MatchServers.match(),
		since = trip.since,
		sentAt = os.time(),
		mode = trip.mode,
	})
	TeleportService:TeleportAsync(trip.place, players, options)
end

-- Sends the squad, and again whoever it didn't work for, until all of them are gone or it gives up.
local function travel(group: { Player }, trip: Trip)
	local tries = 0
	local due = onTrip(group, trip)
	local isAccepted = false
	local since = time()
	local function pause(isFlooded: boolean)
		local left = GIVE_UP_AFTER - (time() - since)
		task.wait(math.clamp(left, 0, if isFlooded then FLOODED_AFTER else AGAIN_AFTER))
	end
	while #onTrip(group, trip) > 0 and time() - since < GIVE_UP_AFTER do
		due = onTrip(due, trip)
		if #due > 0 and tries < TRIES then
			tries += 1
			for _, player in due do
				trip.failed[player] = nil
				sent[player] = true
			end
			local ok, problem = pcall(teleport, due, trip)
			if ok then
				isAccepted = true
				due = {}
			else
				warn(`Teleport try {tries} failed: {problem}`)
				for _, player in due do
					sent[player] = nil
				end
				if tries < TRIES then
					pause(string.find(tostring(problem), "Flooded") ~= nil)
				end
			end
		elseif not isAccepted then
			return
		else
			-- Roblox tells of a failed teleport later, once for each player.
			local isAnyUnderWay, isFlooded, isAnyToRetry = false, false, false
			for _, player in onTrip(group, trip) do
				local result = trip.failed[player]
				if not result then
					isAnyUnderWay = true
				elseif tries < TRIES and not HOPELESS[result] then
					isAnyToRetry = true
					isFlooded = isFlooded or result == Enum.TeleportResult.Flooded
				end
			end
			if isAnyToRetry then
				-- The wait also collects the others who failed, so that they are tried together.
				pause(isFlooded)
				for _, player in onTrip(group, trip) do
					local result = trip.failed[player]
					if result and not HOPELESS[result] then
						table.insert(due, player)
					end
				end
			elseif isAnyUnderWay then
				task.wait(0.1)
			else
				return
			end
		end
	end
end

function MatchTravel.send(players: { Player }, match: string?, since: number?, place: number?): { Player }
	local trip: Trip = {
		match = match,
		place = place or MatchServers.home(),
		since = since,
		way = if match then "Match" else "Hangar",
		mode = if players[1] then Queue.mode(players[1]) else nil,
		party = {},
		bonds = {},
		again = nil,
		failed = {},
	}
	local group: { Player } = {}
	for _, player in players do
		if player.Parent and not moving[player] then
			moving[player] = trip
			table.insert(group, player)
			player:SetAttribute("MovingTo", Maps.on(trip.place).id)
			player:SetAttribute("Moving", trip.way)
			player:SetAttribute("Mustering", true)
		end
	end
	if #group == 0 then
		return group
	end
	task.wait(SCREENS_FOR)

	local stored: { [Player]: boolean } = {}
	together(onTrip(group, trip), function(player)
		-- A test drive that can't be ended must not keep the save from being stored.
		local ok, problem = pcall(TryDrive.stop, player)
		if not ok then
			warn(`Ending the test drive of {player.UserId} failed: {problem}`)
		end
		if PlayerData.handOver(player) then
			stored[player] = true
			leaveNote(player)
		end
	end)
	-- Squads travel together, so one save that isn't stored keeps all of them here. Someone who left doesn't count.
	local isAllStored = true
	for _, player in onTrip(group, trip) do
		isAllStored = isAllStored and stored[player] == true
	end
	if isAllStored then
		for _, player in onTrip(group, trip) do
			table.insert(trip.party, player.UserId)
		end
		trip.bonds = Squads.bonds(onTrip(group, trip))
		travel(group, trip)
	end

	local stayed = onTrip(group, trip)
	for _, player in stayed do
		sent[player] = nil
		Tracking.event(player, "ServerMove", 1, `Failed {trip.way}`)
	end
	together(stayed, function(player)
		PlayerData.takeBack(player)
	end)
	local here = onTrip(stayed, trip)
	for _, player in here do
		moving[player] = nil
		player:SetAttribute("Moving", nil)
		player:SetAttribute("MovingTo", nil)
		player:SetAttribute("Mustering", nil)
	end
	return here
end

-- The match whose server this player came here from, or nothing. Faking it only keeps them out of that match.
function MatchTravel.cameFrom(player: Player): string?
	local data: unknown = player:GetJoinData().TeleportData
	local from: unknown = if type(data) == "table" then (data :: { [string]: unknown }).from else nil
	return if TicketStore.isId(from) then from :: string else nil
end

-- For someone whose lift is up in the arena.
function MatchTravel.landed(player: Player)
	if MatchServers.isOn() then
		task.spawn(TicketStore.saw, player.UserId, Maps.on(game.PlaceId).id)
	end
	local sentAt = arrived[player]
	if sentAt then
		arrived[player] = nil
		Tracking.event(player, "SecondsToArena", math.max(os.time() - sentAt, 0))
	end
end

-- What a player brought from the server they came from. The teleport data comes through their device, so it can be
-- faked: it is only counted, never trusted.
local function arrive(player: Player)
	local join = player:GetJoinData()
	if join.SourceGameId ~= game.GameId then
		return
	end
	local data: unknown = join.TeleportData
	if type(data) == "table" then
		local fields = data :: { [string]: unknown }
		local sentAt, match = fields.sentAt, fields.match
		local now = os.time()
		if type(sentAt) == "number" and sentAt >= now - OLDEST_SENT and sentAt <= now + CLOCKS_APART then
			local way = if type(match) == "string" then "Match" else "Hangar"
			if way == "Match" then
				arrived[player] = sentAt
			end
			Tracking.event(player, "ServerMove", 1, `Arrived {way}`)
		end
	end
	local note = TicketStore.takeNote(player.UserId)
	if note and player.Parent then
		local ends: { [ServerBoost.Kind]: number } = {}
		for _, kind in ServerBoost.KINDS do
			ends[kind] = note[kind]
		end
		ServerBoosts.carry(player, ends)
	end
end

function MatchTravel.start()
	TeleportService.TeleportInitFailed:Connect(
		function(
			player: Instance,
			result: Enum.TeleportResult,
			message: string,
			_place: number,
			options: TeleportOptions?
		)
			if not player:IsA("Player") then
				return
			end
			local trip = moving[player]
			-- "IsTeleporting" means that a move is under way already.
			if not trip or result == Enum.TeleportResult.Success or result == Enum.TeleportResult.IsTeleporting then
				return
			end
			warn(`Teleporting {player.UserId} failed: {result.Name}, {message}`)
			trip.failed[player] = result
			sent[player] = nil
			-- To a match the way is known anyway. A hangar server that is full or gone can't take the others either.
			local isGone = result == Enum.TeleportResult.GameFull or result == Enum.TeleportResult.GameEnded
			trip.again = if trip.match or isGone then nil else options
		end
	)
	Players.PlayerRemoving:Connect(function(player: Player)
		local trip = moving[player]
		if trip then
			if sent[player] then
				Tracking.event(player, "ServerMove", 1, `Sent {trip.way}`)
			end
			trip.failed[player] = nil
		end
		moving[player], sent[player], arrived[player] = nil, nil, nil
	end)
	Players.PlayerAdded:Connect(arrive)
	for _, player in Players:GetPlayers() do
		task.spawn(arrive, player)
	end
end

return MatchTravel
