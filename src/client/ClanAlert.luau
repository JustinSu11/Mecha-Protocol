--!strict
-- The small alert at the top right when someone invites the player to their clan, with Join, No and the time left.
-- Built to the "Invite arrives in the hangar" frame in docs/screens/clans.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Clans = require(Shared:WaitForChild("Clans"))
local UiText = require(Shared:WaitForChild("UiText"))
local ClanLink = require(script.Parent:WaitForChild("ClanLink"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local InviteAlert = require(script.Parent:WaitForChild("InviteAlert"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))

local ClanAlert = {}

local REFRESH_EVERY = 0.2
local PROBLEM_TIME = 4

-- `tagColor` is the color of a clan's tag, and `onJoined` runs after the player joined.
function ClanAlert.start(tagColor: string, onJoined: () -> ())
	local player = Players.LocalPlayer
	local playerGui = player:WaitForChild("PlayerGui")
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local alert = InviteAlert.create("ClanAlert", Color3.fromHex(tagColor), "Join")
	local gui, card, from, name, fill = alert.gui, alert.card, alert.from, alert.name, alert.fill
	local no, join = alert.no, alert.join

	local shown: string? = nil
	-- The clan whose answer is on its way, and a problem to show in place of who asked.
	local answering: string? = nil
	local problem: string? = nil

	local function update()
		local invite = ClanLink.invites()[1]
		local mech = mechs:FindFirstChild(tostring(player.UserId))
		local inMatch = mech ~= nil and mech:GetAttribute("InMatch") == true
		-- The clan window has its own list, and nothing covers a match or its results. The prompts are off in the builder
		-- and while a crate or a reward shows, which the card would cover too.
		local isBusy = not ProximityPromptService.Enabled or HangarMenu.isOpen() or HangarMenu.showsResults()
		-- Where only one card has room, a squad's invite goes first: it ends after 60 seconds, a clan's after 120.
		local squad = playerGui:FindFirstChild("SquadAlert")
		local reach = squad and squad:GetAttribute("Bottom")
		local isSecond = alert.isAlone() and typeof(reach) == "number" and reach > 0
		local wanted = invite ~= nil and not inMatch and not isBusy and not isSecond
		if not invite or not wanted then
			card.Visible = false
			gui:SetAttribute("Bottom", 0)
			return
		end
		if shown ~= invite.clan then
			shown, problem = invite.clan, nil
		end
		alert.place(0)
		if not card.Visible then
			card.Visible = true
			ShopUi.pop(card)
		end
		-- The alerts of the server stand below it. See Hud.
		gui:SetAttribute("Bottom", card.Position.Y.Offset + card.Size.Y.Offset)
		from.Text = problem or `{invite.from} invited you to`
		from.TextColor3 = if problem then ShopUi.colors.short else ShopUi.colors.dim
		name.Text = `{UiText.escape(string.upper(invite.name))} {UiText.colored(`[{invite.tag}]`, tagColor)}`
		local share = UiText.share(invite.expires - workspace:GetServerTimeNow(), Clans.INVITE_SECONDS)
		fill.Size = UDim2.fromScale(share, 1)
		ShopUi.tint(join, if answering then "Off" else "Main")
		join.Text = if answering then "Joining" else "Join"
	end
	local function answer(accept: boolean)
		local clan = shown
		if not clan or answering then
			return
		end
		answering = if accept then clan else nil
		update()
		problem = ClanLink.answer(clan, accept)
		answering = nil
		if accept and not problem then
			onJoined()
		elseif problem then
			-- The server took the invite back, so it goes once the player could read why.
			task.delay(PROBLEM_TIME, ClanLink.drop, clan)
		end
		update()
	end
	no.Activated:Connect(function()
		answer(false)
	end)
	join.Activated:Connect(function()
		answer(true)
	end)
	ClanLink.invitesChanged:Connect(update)
	while true do
		update()
		task.wait(REFRESH_EVERY)
	end
end

return ClanAlert
