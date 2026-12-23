--!strict
-- The card at the bottom while the player rides on the Getaway: whose party it is, when their gift comes, and the way
-- off. Their avatar dances meanwhile. Built to the "aboard" frames in docs/screens/extras.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Emotes = require(Shared:WaitForChild("Emotes"))
local Getaway = require(Shared:WaitForChild("Getaway"))
local Looks = require(Shared:WaitForChild("Looks"))
local UiText = require(Shared:WaitForChild("UiText"))
local GetawayLink = require(script.Parent:WaitForChild("GetawayLink"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local PadKeys = require(script.Parent:WaitForChild("PadKeys"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local GetawayCard = {}

local REFRESH_EVERY = 0.2
-- Screens lower or narrower than this get the phone's sizes, in pixels.
local SMALL = 500
local RED, SCRAP = Color3.fromHex("#ff6a4d"), "FFCF3F"
local FADE = 0.3
local OFF_PAD = Enum.KeyCode.ButtonB

-- Dances until the returned function is called. Everyone sees it, because Roblox copies what a player's avatar does.
local function dance(player: Player): () -> ()
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local animator = humanoid and humanoid:FindFirstChildOfClass("Animator")
	local moves: { string } = {}
	for _, emote in Emotes.list do
		if emote.loops and emote.animation then
			table.insert(moves, emote.animation)
		end
	end
	if not animator or #moves == 0 then
		return function() end
	end
	local animation = Instance.new("Animation")
	animation.AnimationId = moves[math.random(#moves)]
	local track = animator:LoadAnimation(animation)
	-- Below the emote wheel, so riders can still wave.
	track.Priority = Enum.AnimationPriority.Movement
	track.Looped = true
	track:Play(FADE)
	return function()
		track:Stop(FADE)
		track:Destroy()
	end
end

local function statusOf(player: Player, ride: GetawayLink.Ride): string
	local giftAt = player:GetAttribute("RideGiftAt")
	if type(giftAt) == "number" then
		local left = math.max(giftAt - workspace:GetServerTimeNow(), 0)
		return `Free {UiText.colored(`+{Getaway.GIFT} Scrap`, SCRAP)} in {UiText.clock(math.ceil(left))}`
	end
	local lent = player:GetAttribute("LookLoan")
	local look = if type(lent) == "string" then Looks.byId[lent] else nil
	if look and not ride.isMine then
		return `You wear {UiText.colored(look.name, SCRAP)} in your next fight`
	end
	return `The party goes on for {UiText.clock(math.ceil(ride.left))}`
end

function GetawayCard.start()
	local player = Players.LocalPlayer
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "GetawayCard"
	gui.ResetOnSpawn = false
	local card = ShopUi.panel(gui)
	card.AnchorPoint = Vector2.new(0.5, 1)
	card.Position = UDim2.new(0.5, 0, 1, -10)
	card.Active = true
	card.Visible = false
	local stripe = Instance.new("Frame")
	stripe.Size = UDim2.new(1, 0, 0, 4)
	stripe.BackgroundColor3 = RED
	stripe.BorderSizePixel = 0
	stripe.Parent = card
	local title = ShopUi.label(card, "", 18, ShopUi.fonts.title)
	local status = ShopUi.label(card, "", 14)
	status.RichText = true
	for _, label in { title, status } do
		label.TextWrapped = false
		label.TextTruncate = Enum.TextTruncate.AtEnd
	end
	local off = ShopUi.button(card, "Hop off")
	off:AddTag(ShopUi.CONTROL)
	off.AnchorPoint = Vector2.new(1, 0.5)
	off.Activated:Connect(function()
		GetawayLink.ask("HopOff")
	end)
	KeyNames.follow(off, function()
		off.Text = if KeyNames.onPad() then `{KeyNames.pad(OFF_PAD)}  Hop off` else "Hop off"
	end)
	local listen = PadKeys.create("GetawayHopOff", {
		[OFF_PAD] = function()
			GetawayLink.ask("HopOff")
		end,
	})
	gui.Parent = player:WaitForChild("PlayerGui")

	local function place()
		local screen = TvScale.size(gui)
		local isSmall = math.min(screen.X, screen.Y) < SMALL
		local pad, button = if isSmall then 10 else 16, if isSmall then 68 else 110
		card.Size = UDim2.fromOffset(if isSmall then 330 else 480, if isSmall then 60 else 84)
		title.TextSize, status.TextSize = if isSmall then 16 else 23, if isSmall then 12 else 16
		title.Position, status.Position = UDim2.new(0, pad, 0.12, 0), UDim2.new(0, pad, 0.54, 0)
		title.Size = UDim2.new(1, -button - 3 * pad, 0.4, 0)
		status.Size = title.Size
		off.TextSize = if isSmall then 14 else 18
		off.Position = UDim2.new(1, -pad, 0.5, 2)
		off.Size = UDim2.fromOffset(button, if isSmall then 36 else 46)
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
	place()

	local rest: (() -> ())? = nil
	while true do
		local ride = GetawayLink.ride()
		local isAboard = ride ~= nil and player:GetAttribute("Riding") ~= nil
		if isAboard and not rest then
			rest = dance(player)
		elseif rest and not isAboard then
			rest()
			rest = nil
		end
		local shows = isAboard and not HangarMenu.isOpen()
		if ride and shows then
			title.Text = if ride.isMine then "YOUR PARTY" else `{string.upper(ride.owner)}'S PARTY`
			status.Text = statusOf(player, ride)
		end
		if shows and not card.Visible then
			ShopUi.pop(card)
		end
		card.Visible = shows
		listen(shows)
		task.wait(REFRESH_EVERY)
	end
end

return GetawayCard
