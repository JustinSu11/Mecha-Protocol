--!strict
-- Who waits for the next match. Justin decided on 2026-12-24 to have a FIGHT button that queues players, in place of getting
-- ready. One press queues the whole squad, and nobody is queued again without a press.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local MechLayout = require(ReplicatedStorage.Shared.MechLayout)
local Docks = require(script.Parent.Docks)
local PlayerData = require(script.Parent.PlayerData)
local Squads = require(script.Parent.Squads)

local Queue = {}

local queued: { [Player]: boolean } = {}
-- The highest Power this server takes. Nothing while it has no queue: a map with airlocks, where players get ready by
-- standing in one.
local limit: number? = nil

-- Attributes replicate, so the player's screen needs no remote. `QueueProblem` is why they didn't go up with a match.
local function mark(player: Player, isQueued: boolean, problem: string?)
	queued[player] = if isQueued then true else nil
	player:SetAttribute("Queued", if isQueued then true else nil)
	player:SetAttribute("QueueProblem", problem)
end

function Queue.open(highest: number)
	limit = highest
	Players.PlayerRemoving:Connect(function(player)
		queued[player] = nil
	end)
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
	local squad = Squads.of(player)
	for _, other in Players:GetPlayers() do
		if other == player or (Squads.of(other) == squad and not Queue.refusal(other)) then
			mark(other, true)
		end
	end
	return true, nil
end

-- The squadmates whom a press of FIGHT queues too, by name. Asked all the time, so it doesn't look at their mechs.
function Queue.coming(player: Player): string
	local names: { string } = {}
	local squad = Squads.of(player)
	for _, other in Players:GetPlayers() do
		if other ~= player and Squads.of(other) == squad and not away(other) then
			table.insert(names, other.DisplayName)
		end
	end
	table.sort(names)
	return table.concat(names, ", ")
end

-- Takes only this player out.
function Queue.leave(player: Player)
	mark(player, false)
end

function Queue.isIn(player: Player): boolean
	return queued[player] == true
end

function Queue.players(): { Player }
	local list: { Player } = {}
	for _, player in Players:GetPlayers() do
		if queued[player] then
			table.insert(list, player)
		end
	end
	return list
end

-- Call with everyone who went up with a match.
function Queue.launched(players: { Player })
	for _, player in players do
		Queue.leave(player)
	end
end

-- Tells a queued player why they weren't taken along. They stay queued for the next match.
function Queue.keep(player: Player, why: string)
	mark(player, true, why)
end

return Queue
