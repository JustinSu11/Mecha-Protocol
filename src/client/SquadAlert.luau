--!strict
-- The alert at the top right when a pilot invites the player into their squad. Built to the "Someone invites you to
-- their squad" frame in docs/screens/stats.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local UiText = require(Shared:WaitForChild("UiText"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local InviteAlert = require(script.Parent:WaitForChild("InviteAlert"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))
local UiSounds = require(script.Parent:WaitForChild("UiSounds"))

local SquadAlert = {}

type Invite = { id: number, name: string, ends: number }

local REFRESH_EVERY = 0.2
-- How long a problem stays on the card, in seconds.
local NOTE_TIME = 4
-- The server keeps an invite open this long. See SquadInvites.
local OPEN_FOR = 60
local TAG_COLOR = "7FE0FF"

function SquadAlert.start()
	local player = Players.LocalPlayer
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local remote = ReplicatedStorage:WaitForChild("SquadInvite", math.huge)
	local arrived = ReplicatedStorage:WaitForChild("SquadInvited", math.huge)
	if not (remote and remote:IsA("RemoteFunction") and arrived and arrived:IsA("RemoteEvent")) then
		return
	end
	local alert = InviteAlert.create("SquadAlert", ShopUi.colors.head, "Join squad")
	local gui, card = alert.gui, alert.card
	-- The oldest is the one on the card.
	local invites: { Invite } = {}
	local isAnswering = false
	local heard: Invite? = nil
	local note, noteUntil = "", 0

	local function update()
		local isNoted = os.clock() < noteUntil
		while not isNoted and not isAnswering and invites[1] and invites[1].ends <= workspace:GetServerTimeNow() do
			table.remove(invites, 1)
		end
		local invite = invites[1]
		local mech = mechs:FindFirstChild(tostring(player.UserId))
		local inMatch = mech ~= nil and mech:GetAttribute("InMatch") == true
		-- The prompts are off in the builder and while a crate or a reward shows, which the card would cover.
		local isBusy = not ProximityPromptService.Enabled or HangarMenu.isOpen() or HangarMenu.showsResults()
		if not invite or inMatch or isBusy then
			card.Visible = false
			gui:SetAttribute("Bottom", 0)
			return
		end
		-- Below a clan invite, if one is up.
		local clan = player:WaitForChild("PlayerGui"):FindFirstChild("ClanAlert")
		local reach = clan and clan:GetAttribute("Bottom")
		alert.place(if typeof(reach) == "number" then reach else 0)
		gui:SetAttribute("Bottom", card.Position.Y.Offset + card.Size.Y.Offset)
		if not card.Visible then
			card.Visible = true
			ShopUi.pop(card)
		end
		-- Not again when the card comes back after a window closed.
		if heard ~= invite then
			heard = invite
			GameSounds.play("Invite")
		end
		alert.from.Text = if isNoted then note else "Invited you to their squad"
		alert.from.TextColor3 = if isNoted then ShopUi.colors.short else ShopUi.colors.dim
		local host = Players:GetPlayerByUserId(invite.id)
		local tag = host and host:GetAttribute("ClanTag")
		alert.name.Text = UiText.escape(invite.name)
			.. (
				if typeof(tag) == "string" and tag ~= ""
					then ` {UiText.colored(`[{UiText.escape(tag)}]`, TAG_COLOR)}`
					else ""
			)
		alert.fill.Size = UDim2.fromScale(UiText.share(invite.ends - workspace:GetServerTimeNow(), OPEN_FOR), 1)
		ShopUi.tint(alert.join, if isAnswering or isNoted then "Off" else "Main")
	end

	local function answer(accept: boolean)
		local invite = invites[1]
		if not invite or isAnswering or os.clock() < noteUntil then
			return
		end
		isAnswering = true
		update()
		local sent, worked, problem = pcall(function(): (boolean, string?)
			return remote:InvokeServer("answer", invite.id, accept)
		end)
		isAnswering = false
		if accept then
			UiSounds.result(sent and worked == true)
		end
		-- After a yes that worked, the squad's own banner or the ride's countdown takes over.
		if accept and not (sent and worked) then
			note = if sent and type(problem) == "string" then problem else "That didn't work. Try again"
			noteUntil = os.clock() + NOTE_TIME
			update()
			task.wait(NOTE_TIME)
		end
		-- More can have arrived meanwhile, but only behind this one.
		if invites[1] == invite then
			table.remove(invites, 1)
		end
		update()
	end
	alert.no.Activated:Connect(function()
		answer(false)
	end)
	alert.join.Activated:Connect(function()
		answer(true)
	end)
	arrived.OnClientEvent:Connect(function(invite: Invite)
		table.insert(invites, invite)
		update()
	end)
	Players.PlayerRemoving:Connect(function(left)
		for at = #invites, 1, -1 do
			if invites[at].id == left.UserId and not (at == 1 and isAnswering) then
				table.remove(invites, at)
			end
		end
	end)
	while true do
		update()
		task.wait(REFRESH_EVERY)
	end
end

return SquadAlert
