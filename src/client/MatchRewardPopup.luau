--!strict
-- The card that pops up at the end of a match that earned one of the day's match rewards: what it gave, a bar of
-- the day's matches and what comes next. Built to the "Reward at match end" frames in docs/screens/daily/.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local MatchRewards = require(Shared:WaitForChild("MatchRewards"))
local AfterDeath = require(script.Parent:WaitForChild("AfterDeath"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))
local UiSounds = require(script.Parent:WaitForChild("UiSounds"))
local CrateScene = require(script.Parent:WaitForChild("CrateScene"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local RevealScreen = require(script.Parent:WaitForChild("RevealScreen"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local MatchRewardPopup = {}

local colors = ShopUi.colors
-- The pop-in, the same Back easing as the shop's reveal.
local POP_TIME = 0.45
-- The size of the card in pixels, how far down the screen its middle is, and the room it keeps to the edges.
local WIDE, HIGH, MIDDLE, MARGIN = 440, 330, 0.56, 12

local isOpen = false

-- Whether the card is on screen now. Alerts wait for it.
function MatchRewardPopup.isOpen(): boolean
	return isOpen
end

function MatchRewardPopup.start()
	local player = Players.LocalPlayer
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "MatchReward"
	gui.DisplayOrder = 3
	gui.ResetOnSpawn = false
	-- The screen itself stays on. Roblox doesn't update the size of one that is off, and the first card on an upright phone
	-- was too wide because of that.
	local card = ShopUi.panel(gui)
	card.Visible = false
	card.AnchorPoint = Vector2.new(0.5, 0.5)
	card.Position = UDim2.fromScale(0.5, MIDDLE)
	card.Size = UDim2.fromOffset(WIDE, HIGH)
	card.ClipsDescendants = true
	local scale = Instance.new("UIScale")
	scale.Parent = card

	local function line(text: string, size: number, y: number, font: Font?): TextLabel
		local label = ShopUi.label(card, text, size, font or ShopUi.fonts.title)
		label.AnchorPoint = Vector2.new(0.5, 0)
		label.Position = UDim2.fromScale(0.5, y)
		label.Size = UDim2.new(1, -32, 0, size + 8)
		label.TextXAlignment = Enum.TextXAlignment.Center
		label.RichText = true
		ShopUi.outline(label)
		ShopUi.fitText(label, 10)
		return label
	end
	local title = line("", 24, 0.05)
	title.TextColor3 = colors.head
	local coin = Instance.new("Frame")
	coin.AnchorPoint = Vector2.new(0.5, 0)
	coin.Position = UDim2.fromScale(0.5, 0.18)
	coin.Size = UDim2.fromScale(0.18, 0.18)
	coin.SizeConstraint = Enum.SizeConstraint.RelativeXX
	coin.Parent = card
	ShopUi.stroke(coin)
	local coinCorner = ShopUi.corner(coin, 999)
	local gave = line("", 38, 0.45, ShopUi.fonts.number)
	local bar = ShopUi.bar(card, colors.meter)
	bar.frame.AnchorPoint = Vector2.new(0.5, 0)
	bar.frame.Position = UDim2.fromScale(0.5, 0.62)
	bar.frame.Size = UDim2.new(1, -40, 0, 14)
	local nextLine = line("", 15, 0.69, ShopUi.fonts.body)
	local nice = ShopUi.button(card, "Nice!")
	nice.AnchorPoint = Vector2.new(0.5, 1)
	nice.Position = UDim2.new(0.5, 0, 1, -14)
	nice.Size = UDim2.new(1, -32, 0, 46)
	gui.Parent = player:WaitForChild("PlayerGui")

	-- The whole card is smaller on a phone, so it never reaches past the screen.
	local function fit(): number
		local screen = TvScale.size(gui)
		local below = screen.Y * (1 - MIDDLE)
		return math.clamp(math.min((screen.X / 2 - MARGIN) * 2 / WIDE, (below - MARGIN) * 2 / HIGH), 0.4, 1)
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		if isOpen then
			scale.Scale = fit()
		end
	end)

	local function hide()
		if isOpen then
			UiSounds.play("Close")
		end
		isOpen = false
		card.Visible = false
	end
	local function show(matches: number)
		local reward = MatchRewards.at(matches)
		if not reward then
			return
		end
		local last = MatchRewards.list[#MatchRewards.list].matches
		title.Text = `MATCH {matches} REWARD!`
		gave.Text = if reward.scrap then `+{MatchRewards.describe(reward)}` else `+1 {MatchRewards.describe(reward)}`
		gave.TextColor3 = if reward.scrap then colors.scrap else colors.bone
		coin.BackgroundColor3 = if reward.scrap then colors.scrap else Color3.fromHex("#d9a066")
		coinCorner.CornerRadius = UDim.new(if reward.scrap then 1 else 0, if reward.scrap then 0 else 2)
		bar.set(math.min(matches, last) / last, colors.meter)
		local nextOne = MatchRewards.nextOne(matches)
		if nextOne then
			local more = nextOne.matches - matches
			nextLine.Text = `Next: <b>{MatchRewards.describe(nextOne)}</b> after `
				.. `<font color="#ffffff"><b>{more} more {if more == 1 then "match" else "matches"}</b></font>`
		else
			nextLine.Text = "That's every reward today. New ones at midnight UTC."
		end
		isOpen = true
		card.Visible = true
		if not GameSounds.play("Reward") then
			UiSounds.play("Success")
		end
		scale.Scale = 0.4
		TweenService
			:Create(scale, TweenInfo.new(POP_TIME, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = fit() })
			:Play()
	end
	-- A controller starts on Nice!, and B closes the card too. Under a crate's scene or the screen with its parts, the
	-- controller stays with those.
	Pad.panel(
		card,
		function()
			return not CrateScene.isPlaying() and not RevealScreen.isOpen()
		end,
		hide,
		function()
			return nice
		end
	)
	nice.Activated:Connect(hide)

	-- The server sets the match counts of the rewards a match earned as soon as the player is out, which can be a moment
	-- before the match ends. It clears them at the next launch.
	local state = ReplicatedStorage:WaitForChild("MatchState")
	local isTold = false
	local function check()
		local earned = player:GetAttribute("EarnedMatchRewards")
		if typeof(earned) ~= "string" or earned == "" then
			isTold = false
			hide()
			return
		end
		-- In the middle of a match it is on the card for a destroyed mech. Over the results it would hide the table, and
		-- the table would show through it, so it waits until they close.
		local phase = state:GetAttribute("Phase")
		if isTold or phase == "Fight" or phase == "End" or AfterDeath.wasShown() then
			return
		end
		local matches = tonumber(string.split(earned, " ")[1])
		if matches then
			isTold = true
			show(matches)
		end
	end
	player:GetAttributeChangedSignal("EarnedMatchRewards"):Connect(check)
	state:GetAttributeChangedSignal("Phase"):Connect(check)
end

return MatchRewardPopup
