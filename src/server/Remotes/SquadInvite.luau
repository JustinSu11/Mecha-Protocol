--!strict
-- A pilot invites another one standing near them into their squad, and that one says yes or no.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Funnels = require(script.Parent.Parent.Funnels)
local SquadFinder = require(script.Parent.Parent.SquadFinder)
local SquadInvites = require(script.Parent.Parent.SquadInvites)
local Squads = require(script.Parent.Parent.Squads)

local SquadInvite = {}

-- Seconds between two requests, and between two invites.
local SHORTEST_GAP, INVITE_GAP = 0.3, 3
-- How far apart the two may stand, in studs. The wheel opens from much closer, so this leaves room for walking.
local REACH = 40

local function placeOf(player: Player): Vector3?
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	return if root and root:IsA("BasePart") then root.Position else nil
end

local function isNear(one: Player, other: Player): boolean
	local a, b = placeOf(one), placeOf(other)
	return a ~= nil and b ~= nil and (a - b).Magnitude <= REACH
end

function SquadInvite.start()
	local ask = Instance.new("RemoteFunction")
	ask.Name = "SquadInvite"
	ask.Parent = ReplicatedStorage
	-- Tells the guest who invites them and when the invite ends.
	local arrived = Instance.new("RemoteEvent")
	arrived.Name = "SquadInvited"
	arrived.Parent = ReplicatedStorage

	local book: SquadInvites.Book<Player> = { open = {}, quiet = {} }
	local last: { [Player]: number } = {}
	local lastInvite: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player], lastInvite[player] = nil, nil
		SquadInvites.forget(book, player)
	end)

	-- Returns whether it worked, and a problem to show if it didn't. `accept` only counts for an answer.
	ask.OnServerInvoke = function(player: Player, action: unknown, id: unknown, accept: unknown): (boolean, string?)
		local clock, now = os.clock(), workspace:GetServerTimeNow()
		if clock - (last[player] or 0) < SHORTEST_GAP then
			return false, "Please wait a moment"
		end
		last[player] = clock
		-- Players of a Studio test have negative IDs.
		if type(id) ~= "number" or id % 1 ~= 0 or math.abs(id) >= 2 ^ 53 then
			return false, "That isn't a request"
		end
		local other = Players:GetPlayerByUserId(id)
		if not other or other == player then
			return false, "That pilot is gone"
		end
		if action == "invite" then
			if clock - (lastInvite[player] or -math.huge) < INVITE_GAP then
				return false, "Please wait a moment"
			elseif not SquadFinder.isOpen() then
				return false, "Duo isn't open yet"
			elseif Squads.size() > 1 and Squads.of(player) == Squads.of(other) then
				return false, "You are in the same squad already"
			elseif not isNear(player, other) then
				return false, "They are too far away"
			end
			local ends, problem = SquadInvites.ask(book, player, other, now)
			if not ends then
				return false, problem
			end
			lastInvite[player] = clock
			Funnels.squad(player, "Invited")
			arrived:FireClient(other, { id = player.UserId, name = player.DisplayName, ends = ends })
			return true, nil
		elseif action == "answer" and type(accept) == "boolean" then
			if not SquadInvites.answer(book, other, player, accept, now) then
				return false, "That invite ran out"
			elseif not accept then
				return true, nil
			end
			local worked, problem = SquadFinder.team(other, player)
			if worked then
				Funnels.squad(player, "Teamed up")
				Funnels.squad(other, "Teamed up")
			end
			return worked, problem
		end
		return false, "That isn't a request"
	end
end

return SquadInvite
