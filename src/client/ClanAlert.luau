--!strict
-- The small alert at the top right when someone invites the player to their clan, with Join, No and the time left.
-- Built to the "Invite arrives in the hangar" frame in docs/screens/clans.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Clans = require(Shared:WaitForChild("Clans"))
local EdgeColumn = require(Shared:WaitForChild("EdgeColumn"))
local UiText = require(Shared:WaitForChild("UiText"))
local ClanLink = require(script.Parent:WaitForChild("ClanLink"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))

local ClanAlert = {}

local REFRESH_EVERY = 0.2
local PROBLEM_TIME = 4
-- Screens lower than this get the phone's sizes, in pixels.
local SHORT = 500
-- The room the buttons at the right edge need on a phone, names included.
local RIGHT_COLUMN = 170
-- The last button of the edge column. When it is at the right, so are the ones the alert would cover.
local LAST_ROW = 3

-- `tagColor` is the color of a clan's tag, and `onJoined` runs after the player joined.
function ClanAlert.start(tagColor: string, onJoined: () -> ())
	local player = Players.LocalPlayer
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local gui = Instance.new("ScreenGui")
	gui.Name = "ClanAlert"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 2
	local card = ShopUi.panel(gui)
	card.AnchorPoint = Vector2.new(1, 0)
	card.Active = true
	card.Visible = false
	local stripe = Instance.new("Frame")
	stripe.Size = UDim2.new(0, 4, 1, 0)
	stripe.BackgroundColor3 = Color3.fromHex(tagColor)
	stripe.BorderSizePixel = 0
	stripe.Parent = card
	local from = ShopUi.label(card, "", 13)
	from.TextColor3 = ShopUi.colors.dim
	from.TextWrapped = false
	from.TextTruncate = Enum.TextTruncate.AtEnd
	local name = ShopUi.label(card, "", 18, ShopUi.fonts.title)
	name.RichText = true
	name.TextWrapped = false
	name.TextTruncate = Enum.TextTruncate.AtEnd
	local left = Instance.new("Frame")
	left.BackgroundColor3 = ShopUi.colors.line
	left.BorderSizePixel = 0
	left.Parent = card
	local fill = Instance.new("Frame")
	fill.BackgroundColor3 = ShopUi.colors.rust
	fill.BorderSizePixel = 0
	fill.Parent = left
	local no, join = ShopUi.button(card, "No"), ShopUi.button(card, "Join")
	ShopUi.tint(join, "Main")
	for _, button in { no, join } do
		button:AddTag(ShopUi.CONTROL)
	end
	gui.Parent = player:WaitForChild("PlayerGui")

	local shown: string? = nil
	-- The clan whose answer is on its way, and a problem to show in place of who asked.
	local answering: string? = nil
	local problem: string? = nil

	local function place()
		local isShort = gui.AbsoluteSize.Y < SHORT
		local width, pad = if isShort then 230 else 320, if isShort then 9 else 14
		local height = gui.AbsoluteSize.Y
		-- On a phone, the last menu buttons are at the right edge, and the alert stays beside them.
		local isCrowded = EdgeColumn.isRight(LAST_ROW, height, false)
		card.Position = UDim2.new(
			1,
			-(if isCrowded then RIGHT_COLUMN else 16),
			0,
			if isShort then 8 else EdgeColumn.topRight(gui.AbsoluteSize.X, height) + 52
		)
		card.Size = UDim2.fromOffset(width, if isShort then 90 else 116)
		from.TextSize, name.TextSize = if isShort then 12 else 14, if isShort then 15 else 19
		from.Position, from.Size = UDim2.fromOffset(pad, 6), UDim2.new(1, -2 * pad, 0, if isShort then 14 else 18)
		name.Position = UDim2.fromOffset(pad, if isShort then 20 else 25)
		name.Size = UDim2.new(1, -2 * pad, 0, if isShort then 20 else 26)
		left.Position, left.Size = UDim2.fromOffset(pad, if isShort then 44 else 58), UDim2.new(1, -2 * pad, 0, 3)
		local tall = if isShort then 32 else 36
		for _, button in { no, join } do
			button.AnchorPoint = Vector2.new(0, 1)
			button.TextSize = if isShort then 14 else 16
		end
		no.Position, no.Size = UDim2.new(0, pad, 1, -8), UDim2.new(1 / 3, -pad, 0, tall)
		join.Position, join.Size = UDim2.new(1 / 3, 6, 1, -8), UDim2.new(2 / 3, -pad - 6, 0, tall)
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
	place()

	local function update()
		local invite = ClanLink.invites()[1]
		local mech = mechs:FindFirstChild(tostring(player.UserId))
		local inMatch = mech ~= nil and mech:GetAttribute("InMatch") == true
		-- The clan window has its own list, and nothing covers a match or its results.
		local wanted = invite ~= nil and not inMatch and not HangarMenu.isOpen() and not HangarMenu.showsResults()
		if not invite or not wanted then
			card.Visible = false
			gui:SetAttribute("Bottom", 0)
			return
		end
		if shown ~= invite.clan then
			shown, problem = invite.clan, nil
		end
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
