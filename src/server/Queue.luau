--!strict
-- Who waits for the next match. Justin decided on 2026-12-24 to have a FIGHT button that queues players, in place of getting
-- ready. One press queues the whole squad, and nobody is queued again without a press.
-- With matches on their own servers there are two queues: the one of all servers, where MatchFinder looks for a match, and
-- the one of this server. A hangar server only uses its own when the other can't be reached, and a match's server has those
-- in it who came for its match.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local GameConfig = require(ReplicatedStorage.Shared.GameConfig)
local MechLayout = require(ReplicatedStorage.Shared.MechLayout)
local Docks = require(script.Parent.Docks)
local MatchMaker = require(script.Parent.MatchMaker)
local PlayerData = require(script.Parent.PlayerData)
local Squads = require(script.Parent.Squads)

local Queue = {}

type Waiting = { place: "Here" | "Everywhere", since: number, mode: string }

-- `since` is os.time() of the press on FIGHT.
local queued: { [Player]: Waiting } = {}
-- Who is on the way up with a match, with the press on FIGHT that took them there.
local aboard: { [Player]: true } = {}
-- Where a press on FIGHT queues.
local pressed: "Here" | "Everywhere" = "Here"
-- Whether this server is there for one match only.
local isForOneMatch = false
-- The highest Power this server takes. Nothing while it has no queue: a map with airlocks, where players get ready by
-- standing in one.
local limit: number? = nil

-- The mode of this server's own matches, and what each player picked beside FIGHT.
local level = "Solo"
local picked: { [Player]: string } = {}

-- Attributes replicate, so the player's screen needs no remote. `QueueProblem` is why they didn't go up with a match, and
-- `SearchEnds` when the queue of all servers has a match for them at the latest.
local function mark(player: Player, waiting: Waiting?, problem: string?)
	queued[player], aboard[player] = waiting, nil
	player:SetAttribute("Queued", if waiting then true else nil)
	player:SetAttribute("QueueProblem", problem)
	local isSearching = waiting ~= nil and waiting.place == "Everywhere"
	player:SetAttribute("SearchEnds", if waiting and isSearching then waiting.since + MatchMaker.PATIENCE else nil)
end

-- `mode` is the one of this server's own matches.
function Queue.open(highest: number, mode: string)
	limit, level = highest, mode
	Players.PlayerRemoving:Connect(function(player)
		queued[player], aboard[player], picked[player] = nil, nil, nil
	end)
end

-- The mode that a player waits for, or that FIGHT would queue them for. What they picked comes along between servers.
-- Without a pick it is Teams for a squad, which would fight itself in Solo. That default is Claude's choice.
function Queue.mode(player: Player): string
	local waiting = queued[player]
	if waiting then
		return waiting.mode
	end
	local pick = picked[player]
	if pick then
		return pick
	end
	local data: unknown = player:GetJoinData().TeleportData
	local brought: unknown = if type(data) == "table" then (data :: { [string]: unknown }).mode else nil
	if type(brought) == "string" and GameConfig.Levels[brought] then
		return brought
	end
	return if level == "Solo" and #Squads.company(player) > 0 then "Teams" else level
end

-- The player picks a mode. Returns whether it worked, and why not.
function Queue.pick(player: Player, mode: string): (boolean, string?)
	if queued[player] then
		return false, "Leave the queue to change the mode"
	end
	picked[player] = mode
	player:SetAttribute("Mode", mode)
	return true, nil
end

-- From now on FIGHT looks for a match among the players of all servers. `isMatchServer` is whether this server is there
-- for one match only.
function Queue.share(isMatchServer: boolean)
	pressed, isForOneMatch = "Everywhere", isMatchServer
end

-- Everyone who goes into the next match with this player: their squad, and nobody in Solo. On a match's own server
-- strangers are in one squad only for its match, so there it is who fights with the player by choice.
function Queue.party(player: Player): { Player }
	if GameConfig.Levels[Queue.mode(player)].squadSize == 1 then
		return {}
	end
	if isForOneMatch then
		return Squads.company(player)
	end
	local party: { Player } = {}
	local squad = Squads.of(player)
	for _, other in Players:GetPlayers() do
		if other ~= player and Squads.of(other) == squad then
			table.insert(party, other)
		end
	end
	return party
end

-- Why this player can't come now, whatever their mech is like, or nothing.
local function away(player: Player): string?
	local save = PlayerData.get(player)
	if not save then
		return "Your save is still loading"
	end
	local mech = Docks.piloted(player)
	if mech and mech:GetAttribute("InMatch") == true then
		return "You are in a match"
	end
	-- The last step of the first fight is to press FIGHT.
	local lesson = player:GetAttribute("Guide")
	if not save.firstFightDone or (lesson ~= nil and lesson ~= "Airlock") then
		return "Finish or skip your first fight"
	end
	return nil
end

-- Why this player can't go into a match, in words for them, or nothing if they can.
function Queue.refusal(player: Player): string?
	local most = limit
	if not most then
		return "Walk into an airlock to join"
	end
	local why = away(player)
	local save = PlayerData.get(player)
	if why or not save then
		return why
	end
	-- The check that keeps a mech in its dock. The layout can only be worked out once the rest is fine.
	local build = save.builds[save.selected]
	local problem = BuildRules.problems(build, save.owned)[1] or MechLayout.problems(build)[1]
	if problem then
		return `Your mech isn't ready. {problem}`
	end
	if BuildRules.power(build) > most then
		return `Your mech is above the {most} Power limit`
	end
	return nil
end

-- Queues the player and whoever of their squad can come. Returns whether it worked, and why not.
function Queue.join(player: Player): (boolean, string?)
	local why = Queue.refusal(player)
	if why then
		return false, why
	end
	if pressed == "Everywhere" then
		-- They go to the next match's server together.
		for _, mate in Queue.party(player) do
			local mech = Docks.piloted(mate)
			if mech and mech:GetAttribute("InMatch") == true then
				return false, `{mate.DisplayName} is still fighting, and you go together`
			end
			local waiting = queued[mate]
			local isNext = isForOneMatch and waiting ~= nil and waiting.place == "Here"
			if isNext or mate:GetAttribute("Arriving") == true then
				return false, `{mate.DisplayName} is about to fight, and you go together`
			end
		end
	end
	local waiting = queued[player] or { place = pressed, since = os.time(), mode = Queue.mode(player) }
	local coming = { player }
	for _, other in Queue.party(player) do
		local theirs = queued[other]
		if theirs and theirs.mode ~= waiting.mode then
			-- They went for a Solo match.
			continue
		end
		-- A squad waits in one place, so whoever comes later goes where the others are.
		waiting = theirs or waiting
		if not Queue.refusal(other) then
			table.insert(coming, other)
		end
	end
	for _, other in coming do
		mark(other, waiting)
	end
	return true, nil
end

-- Puts only this player in one of the two queues, with the time they have waited already. `problem` tells them why they are
-- in another one than before.
function Queue.put(player: Player, place: "Here" | "Everywhere", since: number, problem: string?)
	-- On a match's own server, everyone is there for its mode.
	local mode = if isForOneMatch then level else Queue.mode(player)
	mark(player, { place = place, since = since, mode = mode }, problem)
end

-- The squadmates whom a press of FIGHT queues too, by name. Asked all the time, so it doesn't look at their mechs.
function Queue.coming(player: Player): string
	local names: { string } = {}
	for _, other in Queue.party(player) do
		if not away(other) then
			table.insert(names, other.DisplayName)
		end
	end
	table.sort(names)
	return table.concat(names, ", ")
end

-- Takes only this player out, and tells them why if it wasn't their choice.
function Queue.leave(player: Player, problem: string?)
	mark(player, nil, problem)
end

-- Whether they wait for a match, or for one in that queue.
function Queue.isIn(player: Player, place: ("Here" | "Everywhere")?): boolean
	local waiting = queued[player]
	return waiting ~= nil and (place == nil or waiting.place == place)
end

-- When the player began to wait, in seconds as given by os.time.
function Queue.since(player: Player): number
	local waiting = queued[player]
	return if waiting then waiting.since else os.time()
end

-- Those who wait for a match on this server, of every mode without `mode`.
function Queue.players(place: ("Here" | "Everywhere")?, mode: string?): { Player }
	local list: { Player } = {}
	for _, player in Players:GetPlayers() do
		local waiting = queued[player]
		if waiting and waiting.place == (place or "Here") and (not mode or waiting.mode == mode) then
			table.insert(list, player)
		end
	end
	return list
end

-- Call with everyone who goes up with a match, when their ride starts.
function Queue.board(players: { Player })
	for _, player in players do
		aboard[player] = true
	end
end

-- Call with them once they are up. Their press on FIGHT is used up then. One who left the queue on the way, such as after
-- a reset, and pressed again waits for the next match.
function Queue.launched(players: { Player })
	for _, player in players do
		if aboard[player] then
			Queue.leave(player)
		end
	end
end

-- Tells a queued player why they weren't taken along. They stay queued for the next match.
function Queue.keep(player: Player, why: string)
	mark(player, queued[player], why)
end

return Queue
