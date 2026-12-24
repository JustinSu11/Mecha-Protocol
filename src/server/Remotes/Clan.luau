--!strict
-- The clan window asks to start a clan, invite, answer an invite, leave, manage pilots, close the clan, and for the
-- roster and the weekly clan board. Who may do what is checked in ClanHall against the stored clan.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Clans = require(ReplicatedStorage.Shared.Clans)
local ClanHall = require(script.Parent.Parent.ClanHall)
local Funnels = require(script.Parent.Parent.Funnels)

local Clan = {}

local TRY_AGAIN = "Clans can't be reached right now. Try again in a minute."
local LONGEST_TEXT = 40

local MANAGE: { [string]: Clans.Action } =
	{ kick = "kick", officer = "officer", member = "member", handover = "handover" }

-- What a request that worked counts as in the analytics.
local STEPS: { [string]: "Founded" | "Invited" | "Joined" | "Left" } =
	{ found = "Founded", invite = "Invited", answer = "Joined", leave = "Left" }

local function isUserId(value: unknown): boolean
	return type(value) == "number" and value % 1 == 0 and value > 0 and value < 2 ^ 53
end

local function isText(value: unknown): boolean
	return type(value) == "string" and #value <= LONGEST_TEXT
end

function Clan.start()
	local ask = Instance.new("RemoteFunction")
	ask.Name = "Clan"
	ask.Parent = ReplicatedStorage

	local last: { [Player]: { [string]: number } } = {}
	local busy: { [Player]: boolean } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
		busy[player] = nil
	end)

	-- Returns whether it worked, then the answer or a problem to show.
	ask.OnServerInvoke = function(player: Player, action: unknown, a: unknown, b: unknown): (boolean, unknown)
		if type(action) ~= "string" then
			return false, "That isn't a request"
		end
		local now = os.clock()
		local times = last[player] or {}
		last[player] = times
		if
			busy[player]
			or now - (times.any or 0) < Clans.REQUEST_GAP
			or now - (times[action] or 0) < (Clans.REQUEST_WAIT[action] or 0)
		then
			return false, "Please wait a moment"
		end

		local answer: unknown = nil
		local problem: string? = nil
		busy[player] = true
		local ok, failure = pcall(function()
			if action == "info" then
				local clan, pilots, score = ClanHall.roster(player)
				local info: Clans.Info =
					{ clan = clan, pilots = pilots, score = score, invites = ClanHall.invitesOf(player) }
				answer = info
			elseif action == "board" then
				answer = ClanHall.board()
			elseif action == "found" and isText(a) and isText(b) then
				problem = ClanHall.found(player, a :: string, b :: string)
			elseif action == "invite" and isUserId(a) then
				local target = Players:GetPlayerByUserId(a :: number)
				problem = if target then ClanHall.invite(player, target) else "That pilot isn't in this server"
			elseif action == "answer" and isText(a) and type(b) == "boolean" then
				problem = ClanHall.answer(player, a :: string, b)
			elseif action == "leave" then
				problem = ClanHall.leave(player)
			elseif action == "disband" then
				problem = ClanHall.disband(player)
			elseif type(action) == "string" and MANAGE[action] and isUserId(a) then
				problem = ClanHall.manage(player, MANAGE[action], a :: number)
			else
				problem = "That isn't a request"
			end
		end)
		busy[player] = nil
		times.any = now
		-- Only actions with a wait of their own are noted, so made-up names can't pile up.
		if Clans.REQUEST_WAIT[action] then
			times[action] = now
		end
		if not ok then
			warn(`Clan request {action} from {player.UserId} failed: {failure}`)
			return false, TRY_AGAIN
		elseif problem then
			return false, problem
		end
		-- Turning an invite down is an answer too.
		if STEPS[action] and not (action == "answer" and b == false) then
			Funnels.clan(player, STEPS[action])
		end
		return true, answer
	end
end

return Clan
