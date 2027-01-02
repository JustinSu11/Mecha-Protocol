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
local CrateScene = require(script.Parent:WaitForChild("CrateScene"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local RevealScreen = require(script.Parent:WaitForChild("RevealScreen"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
local UiImages = require(script.Parent:WaitForChild("UiImages"))
local UiSparks = require(script.Parent:WaitForChild("UiSparks"))

local MatchRewardPopup = {}

local colors = ShopUi.colors
-- The pop-in, the same Back easing as the shop's reveal.
local POP_TIME = 0.45
-- When the sparks fly: the card is about as big as it gets by then.
local SPARKS_AT = 0.25
-- The size of the card in pixels, how far down the screen its middle is, and the room it keeps to the edges.
local WIDE, HIGH, MIDDLE, MARGIN = 440, 330, 0.56, 12
-- The room at the card's sides, the plate with the reward, its line on top and its picture, in pixels.
local SIDE, PLATE_AT, PLATE_HIGH, EDGE, ICON = 16, 60, 148, 3, 72
-- How often it looks whether the player is in their mech, in seconds.
local LOOK_EVERY = 0.1
-- A crate's color, and how much of the reward's color the top of its plate has.
local CRATE_COLOR, TINT = Color3.fromHex("#c77dff"), 0.27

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

	-- The plate with what the match gave, like the reward cards on the results.
	local plate = Instance.new("Frame")
	plate.Position = UDim2.fromOffset(SIDE, PLATE_AT)
	plate.Size = UDim2.new(1, -2 * SIDE, 0, PLATE_HIGH)
	plate.BorderSizePixel = 0
	plate.Parent = card
	local edge = Instance.new("Frame")
	edge.Size = UDim2.new(1, 0, 0, EDGE)
	edge.BorderSizePixel = 0
	edge.Parent = plate
	-- The sparks go between the plate and the picture.
	local bed = UiSparks.bed(card)
	-- The Scrap, or the model of the crate.
	local picture = Instance.new("ImageLabel")
	picture.BackgroundTransparency = 1
	picture.AnchorPoint = Vector2.new(0.5, 0)
	picture.Position = UDim2.new(0.5, 0, 0, PLATE_AT + 12)
	picture.Size = UDim2.fromOffset(ICON, ICON)
	picture.Parent = card
	local crate = Instance.new("ViewportFrame")
	crate.BackgroundTransparency = 1
	crate.AnchorPoint = picture.AnchorPoint
	crate.Position = picture.Position
	crate.Size = UDim2.fromOffset(1.5 * ICON, ICON)
	crate.Parent = card

	local function line(text: string, size: number, y: number, font: Font?): TextLabel
		local label = ShopUi.label(card, text, size, font or ShopUi.fonts.title)
		label.AnchorPoint = Vector2.new(0.5, 0)
		label.Position = UDim2.new(0.5, 0, 0, y)
		label.Size = UDim2.new(1, -2 * SIDE, 0, ShopUi.text(size))
		label.TextXAlignment = Enum.TextXAlignment.Center
		label.RichText = true
		ShopUi.fitText(label, 10)
		return label
	end
	local title = line("", 24, 14)
	title.TextColor3 = colors.head
	local gave = line("", 30, PLATE_AT + 86, ShopUi.fonts.number)
	local bar = ShopUi.bar(card, colors.meter)
	bar.frame.AnchorPoint = Vector2.new(0.5, 0)
	bar.frame.Position = UDim2.new(0.5, 0, 0, PLATE_AT + PLATE_HIGH + 12)
	bar.frame.Size = UDim2.new(1, -2 * SIDE, 0, 8)
	local nextLine = line("", 14, PLATE_AT + PLATE_HIGH + 26, ShopUi.fonts.body)
	nextLine.TextColor3 = colors.dim
	local nice = ShopUi.button(card, "Nice!")
	ShopUi.tint(nice, "Main")
	nice.TextSize = ShopUi.text(15)
	nice.AnchorPoint = Vector2.new(0.5, 1)
	nice.Position = UDim2.new(0.5, 0, 1, -14)
	nice.Size = UDim2.new(1, -2 * SIDE, 0, ShopUi.tall(34))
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
		local color = if reward.scrap then colors.scrap else CRATE_COLOR
		ShopUi.fade(plate, colors.steel:Lerp(color, TINT), colors.steel)
		edge.BackgroundColor3 = color
		picture.Visible, crate.Visible = reward.scrap ~= nil, reward.crate ~= nil
		if reward.crate then
			PartPreview.crate(crate, reward.crate)
		else
			picture.Image = UiImages.scrapReward(reward.scrap or 0) or ""
		end
		bar.set(math.min(matches, last) / last, colors.meter)
		local nextOne = MatchRewards.nextOne(matches)
		local more = nextOne.matches - matches
		nextLine.Text = `Next: <b>{MatchRewards.describe(nextOne)}</b> after `
			.. `<font color="#ffffff"><b>{more} more {if more == 1 then "match" else "matches"}</b></font>`
		isOpen = true
		card.Visible = true
		GameSounds.play("Reward")
		scale.Scale = 0.4
		TweenService
			:Create(scale, TweenInfo.new(POP_TIME, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = fit() })
			:Play()
		task.delay(SPARKS_AT, function()
			if isOpen then
				local spot = { x = WIDE / 2, y = PLATE_AT + 12 + ICON / 2, width = ICON, height = ICON }
				UiSparks.burst(bed, spot, UiSparks.USUAL)
			end
		end)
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
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local isTold, wasPiloting = false, false
	-- In the mech the mouse is locked and turns the view, so nobody could press Nice!, and FIGHT waited behind the card.
	local function isPiloting(): boolean
		local mech = mechs:FindFirstChild(tostring(player.UserId))
		return mech ~= nil and mech:GetAttribute("Piloted") == true
	end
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
		-- The scores on the results can stay open into the break.
		local isOver = player:GetAttribute("ResultsUp") == true
		if isTold or isOver or isPiloting() or phase == "Fight" or phase == "End" or AfterDeath.wasShown() then
			return
		end
		local matches = tonumber(string.split(earned, " ")[1])
		if matches then
			isTold = true
			show(matches)
		end
	end
	player:GetAttributeChangedSignal("EarnedMatchRewards"):Connect(check)
	player:GetAttributeChangedSignal("ResultsUp"):Connect(check)
	state:GetAttributeChangedSignal("Phase"):Connect(check)
	while true do
		local now = isPiloting()
		if now and not wasPiloting then
			hide()
		elseif wasPiloting and not now then
			check()
		end
		wasPiloting = now
		task.wait(LOOK_EVERY)
	end
end

return MatchRewardPopup
