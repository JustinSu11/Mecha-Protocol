--!strict
-- The card that pops up at the end of a match that earned one of the day's match rewards: what it gave, a bar of
-- the day's matches and what comes next. Built to the "Reward at match end" frames in docs/screens/daily/.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local MatchRewards = require(Shared:WaitForChild("MatchRewards"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))

local MatchRewardPopup = {}

local colors = ShopUi.colors
local RAYS = 12
-- Turns a second, in degrees.
local RAY_SPEED = 25
-- The pop-in, the same Back easing as the shop's reveal.
local POP_TIME = 0.45

function MatchRewardPopup.start()
	local player = Players.LocalPlayer
	local gui = Instance.new("ScreenGui")
	gui.Name = "MatchReward"
	gui.DisplayOrder = 3
	gui.ResetOnSpawn = false
	gui.Enabled = false
	local card = ShopUi.panel(gui)
	card.AnchorPoint = Vector2.new(0.5, 0.5)
	card.Position = UDim2.fromScale(0.5, 0.56)
	card.Size = UDim2.fromOffset(440, 330)
	card.BackgroundColor3 = colors.steel
	card.ClipsDescendants = true
	local edge = card:FindFirstChildOfClass("UIStroke")
	if edge then
		edge.Thickness = 4
	end
	local fit = Instance.new("UISizeConstraint")
	fit.MaxSize = Vector2.new(440, 330)
	fit.Parent = card
	local aspect = Instance.new("UIAspectRatioConstraint")
	aspect.AspectRatio = 440 / 330
	aspect.Parent = card
	local scale = Instance.new("UIScale")
	scale.Parent = card

	-- Light rays behind everything, turning slowly.
	local rays = Instance.new("Frame")
	rays.AnchorPoint = Vector2.new(0.5, 0.5)
	rays.Position = UDim2.fromScale(0.5, 0.42)
	rays.Size = UDim2.fromScale(1.6, 1.6)
	rays.SizeConstraint = Enum.SizeConstraint.RelativeXX
	rays.BackgroundTransparency = 1
	rays.Parent = card
	for index = 1, RAYS do
		local ray = Instance.new("Frame")
		ray.AnchorPoint = Vector2.new(0.5, 0.5)
		ray.Position = UDim2.fromScale(0.5, 0.5)
		ray.Size = UDim2.fromScale(0.07, 1)
		ray.Rotation = index * 180 / RAYS
		ray.BackgroundColor3 = Color3.new(1, 1, 1)
		ray.BackgroundTransparency = 0.88
		ray.BorderSizePixel = 0
		ray.Parent = rays
	end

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
	title.TextColor3 = colors.rust
	local coin = Instance.new("Frame")
	coin.AnchorPoint = Vector2.new(0.5, 0)
	coin.Position = UDim2.fromScale(0.5, 0.18)
	coin.Size = UDim2.fromScale(0.18, 0.18)
	coin.SizeConstraint = Enum.SizeConstraint.RelativeXX
	coin.Parent = card
	ShopUi.stroke(coin)
	local coinCorner = ShopUi.corner(coin, 999)
	local gave = line("", 38, 0.45, ShopUi.fonts.number)
	local bar = ShopUi.bar(card, colors.rust)
	bar.frame.AnchorPoint = Vector2.new(0.5, 0)
	bar.frame.Position = UDim2.fromScale(0.5, 0.62)
	bar.frame.Size = UDim2.new(1, -40, 0, 14)
	local nextLine = line("", 15, 0.69, ShopUi.fonts.body)
	local nice = ShopUi.button(card, "Nice!")
	nice.AnchorPoint = Vector2.new(0.5, 1)
	nice.Position = UDim2.new(0.5, 0, 1, -14)
	nice.Size = UDim2.new(1, -32, 0, 46)
	gui.Parent = player:WaitForChild("PlayerGui")

	local spin: RBXScriptConnection? = nil
	local function hide()
		gui.Enabled = false
		if spin then
			spin:Disconnect()
			spin = nil
		end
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
		coinCorner.CornerRadius = UDim.new(if reward.scrap then 1 else 0, if reward.scrap then 0 else 8)
		bar.set(math.min(matches, last) / last, colors.rust)
		local nextOne = MatchRewards.nextOne(matches)
		if nextOne then
			local more = nextOne.matches - matches
			nextLine.Text = `Next: <b>{MatchRewards.describe(nextOne)}</b> after `
				.. `<font color="#ffcf2e"><b>{more} more {if more == 1 then "match" else "matches"}</b></font>`
		else
			nextLine.Text = "That's every reward today. New ones at midnight UTC."
		end
		gui.Enabled = true
		scale.Scale = 0.4
		TweenService
			:Create(scale, TweenInfo.new(POP_TIME, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 })
			:Play()
		if not spin then
			spin = RunService.PreRender:Connect(function(step: number)
				rays.Rotation = (rays.Rotation + RAY_SPEED * step) % 360
			end)
		end
	end
	nice.Activated:Connect(hide)

	-- The server sets the match counts of the rewards a match earned at its end, and clears them at the next launch.
	local function check()
		local earned = player:GetAttribute("EarnedMatchRewards")
		if typeof(earned) ~= "string" or earned == "" then
			hide()
			return
		end
		local matches = tonumber(string.split(earned, " ")[1])
		if matches then
			show(matches)
		end
	end
	player:GetAttributeChangedSignal("EarnedMatchRewards"):Connect(check)
end

return MatchRewardPopup
