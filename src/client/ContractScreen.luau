--!strict
-- The Daily window: today's match rewards and today's three contracts, each on a tab, in the shop's look. Built to
-- the frames in docs/screens/daily/. Code draws the plates and icons until their images are uploaded.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Achievements = require(Shared:WaitForChild("Achievements"))
local Contracts = require(Shared:WaitForChild("Contracts"))
local MatchRewards = require(Shared:WaitForChild("MatchRewards"))
local UiText = require(Shared:WaitForChild("UiText"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))

local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local ContractScreen = {}

local REFRESH_EVERY = 0.2
local TABS = { "Match rewards", "Contracts" }
local colors = ShopUi.colors
-- The 10th reward is the last of the day, so it is bigger, purple and glows (rarity that gets louder).
local BEST_FILL = { Color3.fromHex("#7a4dff"), Color3.fromHex("#3f1fa8") }
local CARD_FILL = { Color3.fromHex("#46586c"), Color3.fromHex("#364759") }
local EARNED_FILL = { Color3.fromHex("#364759"), Color3.fromHex("#263444") }
local TOP_HEIGHT, LABEL_HEIGHT, RULE_HEIGHT, FOOT_HEIGHT = 56, 26, 22, 30
local LEAST_TEXT = 10
-- The widest a reward card gets, its height for its width, and how much bigger the best one is.
local CARD_MOST, CARD_TALL, BEST_SCALE = 104, 1.92, 1.17

local function fill(item: GuiObject, pair: { Color3 })
	local found = item:FindFirstChild("Fill")
	local gradient = if found and found:IsA("UIGradient") then found else Instance.new("UIGradient")
	gradient.Name = "Fill"
	gradient.Rotation = 90
	gradient.Color = ColorSequence.new(pair[1], pair[2])
	gradient.Parent = item
	item.BackgroundColor3 = Color3.new(1, 1, 1)
end

-- A flat tag of text, such as "1 MORE!" or a contract's tier.
local function pill(parent: Instance, text: string, background: Color3, textColor: Color3, size: number): TextLabel
	local label = ShopUi.label(parent, text, size, ShopUi.fonts.title)
	label.BackgroundTransparency = 0
	label.BackgroundColor3 = background
	label.TextColor3 = textColor
	label.TextWrapped = false
	label.TextXAlignment = Enum.TextXAlignment.Center
	label.AutomaticSize = Enum.AutomaticSize.X
	label.Size = UDim2.fromOffset(0, size + 8)
	ShopUi.pad(label, 9, 0)
	ShopUi.corner(label, 2)
	return label
end

-- Keeps a label on its line where it is narrow, with smaller text.
local function shrink(label: TextLabel)
	local limit = Instance.new("UITextSizeConstraint")
	limit.MaxTextSize = label.TextSize
	limit.MinTextSize = LEAST_TEXT
	limit.Parent = label
	label.TextScaled = true
end

-- The white disc with a green tick on something earned or done.
local function tick(parent: Instance): Frame
	local disc = Instance.new("Frame")
	disc.Name = "Tick"
	disc.AnchorPoint = Vector2.new(1, 0)
	disc.Position = UDim2.new(1, -6, 0, 6)
	disc.Size = UDim2.fromOffset(28, 28)
	disc.BackgroundColor3 = Color3.new(1, 1, 1)
	disc.ZIndex = 3
	ShopUi.corner(disc, 999)
	ShopUi.stroke(disc, nil, 2)
	local mark = ShopUi.label(disc, "✓", 18, ShopUi.fonts.title)
	mark.Size = UDim2.fromScale(1, 1)
	mark.TextXAlignment = Enum.TextXAlignment.Center
	mark.TextColor3 = colors.good
	mark.ZIndex = 3
	disc.Parent = parent
	return disc
end

-- The three crate rewards share their model with the opening scene.
local function icon(parent: Instance, reward: MatchRewards.Reward)
	if reward.crate then
		local view = Instance.new("ViewportFrame")
		view.Name = "RewardCrate"
		view.BackgroundTransparency = 1
		view.AnchorPoint = Vector2.new(0.5, 0.5)
		view.Position = UDim2.fromScale(0.5, 0.4)
		view.Size = UDim2.fromScale(0.87, 0.58)
		view.Parent = parent
		PartPreview.crate(view, reward.crate)
		return
	end
	local shape = Instance.new("Frame")
	shape.AnchorPoint = Vector2.new(0.5, 0.5)
	shape.Position = UDim2.fromScale(0.5, 0.4)
	shape.Size = UDim2.fromScale(0.5, 0.5)
	shape.SizeConstraint = Enum.SizeConstraint.RelativeXX
	shape.Parent = parent
	ShopUi.stroke(shape)
	shape.BackgroundColor3 = colors.scrap
	ShopUi.corner(shape, 999)
	local hole = Instance.new("Frame")
	hole.AnchorPoint = Vector2.new(0.5, 0.5)
	hole.Position = UDim2.fromScale(0.5, 0.5)
	hole.Size = UDim2.fromScale(0.36, 0.36)
	hole.BackgroundColor3 = Color3.fromHex("#b8860b")
	ShopUi.corner(hole, 999)
	ShopUi.stroke(hole, nil, 2)
	hole.Parent = shape
end

type Card = {
	holder: Frame,
	card: Frame,
	stroke: UIStroke,
	tick: Frame,
	more: TextLabel,
	best: TextLabel?,
	match: TextLabel,
	reward: MatchRewards.Reward,
}

-- One reward: a tall card with its icon and what it gives, and the match that earns it underneath.
local function rewardCard(parent: Instance, reward: MatchRewards.Reward, isBest: boolean): Card
	local holder = Instance.new("Frame")
	holder.BackgroundTransparency = 1
	holder.LayoutOrder = reward.matches
	holder.Parent = parent
	local card = ShopUi.panel(holder)
	card.AnchorPoint = Vector2.new(0.5, 1)
	card.Position = UDim2.new(0.5, 0, 1, -LABEL_HEIGHT)
	fill(card, if isBest then BEST_FILL else CARD_FILL)
	local stroke = card:FindFirstChildOfClass("UIStroke") :: UIStroke
	icon(card, reward)
	local gives = ShopUi.label(card, "", 22, ShopUi.fonts.number)
	gives.AnchorPoint = Vector2.new(0, 1)
	gives.Position = UDim2.new(0, 0, 1, if reward.scrap then -26 else -14)
	gives.Size = UDim2.new(1, 0, 0, 26)
	gives.TextXAlignment = Enum.TextXAlignment.Center
	ShopUi.outline(gives)
	if reward.scrap then
		gives.Text = UiText.number(reward.scrap)
		gives.TextColor3 = colors.scrap
		local unit = ShopUi.label(card, "Scrap", 13)
		unit.AnchorPoint = Vector2.new(0, 1)
		unit.Position = UDim2.new(0, 0, 1, -10)
		unit.Size = UDim2.new(1, 0, 0, 16)
		unit.TextXAlignment = Enum.TextXAlignment.Center
		unit.TextColor3 = colors.dim
	else
		gives.Text = MatchRewards.describe(reward)
		gives.FontFace = ShopUi.fonts.title
		gives.TextSize = 20
	end
	ShopUi.fitText(gives)
	local more = pill(card, "", colors.hazard, colors.ink, 13)
	more.AnchorPoint = Vector2.new(0.5, 0.5)
	more.Position = UDim2.fromScale(0.5, 0)
	more.ZIndex = 3
	local best: TextLabel? = nil
	if isBest then
		local tag = pill(card, "FINAL", Color3.fromHex("#b45cff"), Color3.new(1, 1, 1), 13)
		tag.AnchorPoint = Vector2.new(0.5, 0.5)
		tag.Position = UDim2.fromScale(0.5, 0)
		tag.ZIndex = 3
		best = tag
	end
	local match = ShopUi.label(holder, `Match {reward.matches}`, 16, ShopUi.fonts.title)
	match.AnchorPoint = Vector2.new(0, 1)
	match.Position = UDim2.fromScale(0, 1)
	match.Size = UDim2.new(1, 0, 0, LABEL_HEIGHT - 4)
	match.TextXAlignment = Enum.TextXAlignment.Center
	return {
		holder = holder,
		card = card,
		stroke = stroke,
		tick = tick(card),
		more = more,
		best = best,
		match = match,
		reward = reward,
	}
end

-- A count, the words after it and a timer at the right, across the top of a tab.
local function topLine(parent: Instance): (TextLabel, TextLabel, Frame, TextLabel)
	local top = Instance.new("Frame")
	top.BackgroundTransparency = 1
	top.Size = UDim2.new(1, 0, 0, TOP_HEIGHT)
	top.Parent = parent
	local count = ShopUi.label(top, "0", 44, ShopUi.fonts.number)
	count.Size = UDim2.fromOffset(60, TOP_HEIGHT)
	count.TextWrapped = false
	local words = ShopUi.label(top, "", 18, ShopUi.fonts.title)
	words.Position = UDim2.fromOffset(52, 6)
	words.Size = UDim2.fromOffset(200, TOP_HEIGHT - 6)
	words.TextColor3 = colors.dim
	words.TextWrapped = false
	local timer = pill(top, "", colors.well, colors.rust, 16)
	timer.AnchorPoint = Vector2.new(1, 0.5)
	timer.Position = UDim2.fromScale(1, 0.5)
	timer.RichText = true
	return count, words, top, timer
end

function ContractScreen.start()
	local player = Players.LocalPlayer
	local menu = HangarMenu.create("Daily", -3, true, true)
	local scrap = ShopUi.scrapPill(menu.window.header)
	scrap.AnchorPoint = Vector2.new(1, 0.5)
	scrap.Position = UDim2.new(1, -66, 0.5, -2)
	scrap.Size = UDim2.fromOffset(0, 40)
	menu.panel.Position = UDim2.fromOffset(0, ShopUi.TABS_HEIGHT)
	menu.panel.Size = UDim2.new(1, 0, 1, -ShopUi.TABS_HEIGHT)
	local tabs = ShopUi.tabs(menu.window.body, TABS)
	local subtitle = ShopUi.label(menu.window.header, "", 15)
	subtitle.Position = UDim2.fromOffset(110, 0)
	subtitle.Size = UDim2.new(0.4, 0, 1, -4)
	subtitle.TextColor3 = colors.dim
	subtitle.TextWrapped = false
	subtitle.TextTruncate = Enum.TextTruncate.AtEnd

	-- Each tab is one page that fills the window and doesn't scroll.
	local function page(): Frame
		local frame = Instance.new("Frame")
		frame.BackgroundTransparency = 1
		frame.Size = UDim2.fromScale(1, 1)
		frame.Parent = menu.window.body
		return frame
	end
	menu.panel.Visible = false
	local rewardsPage, contractsPage = page(), page()
	for _, frame in { rewardsPage, contractsPage } do
		frame.Position = UDim2.fromOffset(0, ShopUi.TABS_HEIGHT)
		frame.Size = UDim2.new(1, 0, 1, -ShopUi.TABS_HEIGHT)
		ShopUi.pad(frame, 20, 6)
	end

	-- Match rewards.
	local played, playedWords, rewardsTop, rewardsTimer = topLine(rewardsPage)
	local progress = ShopUi.bar(rewardsTop, colors.rust)
	progress.frame.AnchorPoint = Vector2.new(0, 0.5)
	progress.frame.Position = UDim2.new(0, 260, 0.5, 0)
	local row = Instance.new("Frame")
	row.BackgroundTransparency = 1
	row.Position = UDim2.fromOffset(0, TOP_HEIGHT)
	row.Parent = rewardsPage
	local rowLayout = ShopUi.list(row, 12, true)
	rowLayout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	rowLayout.VerticalAlignment = Enum.VerticalAlignment.Bottom
	local last = MatchRewards.list[#MatchRewards.list]
	local cards: { Card } = {}
	for order, reward in MatchRewards.list do
		cards[order] = rewardCard(row, reward, reward == last)
	end
	local rule = ShopUi.label(
		rewardsPage,
		"Only matches where you deal damage count. Rewards arrive on their own at the end of the match.",
		14
	)
	rule.TextXAlignment = Enum.TextXAlignment.Center
	rule.TextColor3 = colors.dim
	shrink(rule)
	local nextLine = ShopUi.label(rewardsPage, "", 16)
	nextLine.AnchorPoint = Vector2.new(0, 1)
	nextLine.Position = UDim2.fromScale(0, 1)
	nextLine.Size = UDim2.new(1, 0, 0, FOOT_HEIGHT)
	nextLine.RichText = true

	-- Contracts.
	local done, doneWords, _, contractsTimer = topLine(contractsPage)
	doneWords.Text = "/ 3 done today"
	local contractRow = Instance.new("Frame")
	contractRow.BackgroundTransparency = 1
	contractRow.Position = UDim2.fromOffset(0, TOP_HEIGHT + 6)
	contractRow.Size = UDim2.new(1, 0, 1, -(TOP_HEIGHT + 6 + RULE_HEIGHT + 8))
	contractRow.Parent = contractsPage
	local contractLayout = Instance.new("UIGridLayout")
	contractLayout.CellPadding = UDim2.fromOffset(16, 0)
	contractLayout.SortOrder = Enum.SortOrder.LayoutOrder
	contractLayout.Parent = contractRow
	type ContractCard = { tier: TextLabel, name: TextLabel, bar: ShopUi.Bar, count: TextLabel, tick: Frame }
	local contractCards: { ContractCard } = {}
	for order, tierName in { "Easy", "Medium", "Hard" } do
		local card = ShopUi.panel(contractRow)
		card.LayoutOrder = order
		fill(card, CARD_FILL)
		ShopUi.pad(card, 16, 14)
		local tier = pill(card, tierName, colors.well, colors.rust, 13)
		local name = ShopUi.label(card, "", 22, ShopUi.fonts.title)
		name.Position = UDim2.fromOffset(0, 30)
		name.Size = UDim2.new(1, -30, 0, 54)
		name.TextYAlignment = Enum.TextYAlignment.Top
		ShopUi.outline(name)
		ShopUi.fitText(name, 14)
		local bar = ShopUi.bar(card, colors.rust)
		bar.frame.Position = UDim2.fromOffset(0, 90)
		bar.frame.Size = UDim2.new(1, 0, 0, 16)
		local count = ShopUi.label(card, "", 15, ShopUi.fonts.number)
		count.Position = UDim2.fromOffset(0, 112)
		count.Size = UDim2.new(1, 0, 0, 20)
		count.RichText = true
		shrink(count)
		local gives = ShopUi.label(card, "Gives  <b>Rustbox</b>", 16)
		gives.AnchorPoint = Vector2.new(0, 1)
		gives.Position = UDim2.fromScale(0, 1)
		gives.Size = UDim2.new(1, 0, 0, 22)
		gives.RichText = true
		gives.TextColor3 = colors.dim
		contractCards[order] = { tier = tier, name = name, bar = bar, count = count, tick = tick(card) }
	end
	local contractRule = ShopUi.label(
		contractsPage,
		"Same three for everyone. Only matches count. The crate arrives at the end of the match that finishes it.",
		14
	)
	contractRule.AnchorPoint = Vector2.new(0, 1)
	contractRule.Position = UDim2.fromScale(0, 1)
	contractRule.Size = UDim2.new(1, 0, 0, RULE_HEIGHT)
	contractRule.TextXAlignment = Enum.TextXAlignment.Center
	contractRule.TextColor3 = colors.dim
	shrink(contractRule)

	local openTab = TABS[1]
	local seenDay = -1
	local function pick(name: string)
		openTab = name
		for other, tab in tabs do
			ShopUi.pickTab(tab, other == name)
		end
		rewardsPage.Visible = name == TABS[1]
		contractsPage.Visible = name == TABS[2]
		subtitle.Text = if name == TABS[1] then "Play more, get more" else "Three jobs, three crates"
	end
	for name, tab in tabs do
		tab.Activated:Connect(function()
			pick(name)
		end)
	end
	pick(openTab)

	-- Sizes the reward cards to the window: as wide as fits six across, no taller than the room.
	local function layOut()
		local width, height = rewardsPage.AbsoluteSize.X - 40, rewardsPage.AbsoluteSize.Y - 12
		local room = height - TOP_HEIGHT - RULE_HEIGHT - FOOT_HEIGHT - 16
		local count = #MatchRewards.list
		local gap = if width < 700 then 8 else 14
		rowLayout.Padding = UDim.new(0, gap)
		local across = (width - gap * (count - 1) - 6) / (count - 1 + BEST_SCALE)
		local cardWidth = math.floor(math.min(CARD_MOST, across, (room - LABEL_HEIGHT - 18) / CARD_TALL / BEST_SCALE))
		local cardHeight = math.floor(cardWidth * CARD_TALL)
		for _, item in cards do
			local scale = if item.best then BEST_SCALE else 1
			local w, h = math.floor(cardWidth * scale), math.floor(cardHeight * scale)
			item.holder.Size = UDim2.fromOffset(w + 8, h + LABEL_HEIGHT + 14)
			item.card.Size = UDim2.fromOffset(w, h)
		end
		local rowHeight = math.floor(cardHeight * BEST_SCALE) + LABEL_HEIGHT + 14
		local top = TOP_HEIGHT + math.max(4, (room - rowHeight) // 2)
		row.Position = UDim2.fromOffset(0, top)
		row.Size = UDim2.new(1, 0, 0, rowHeight)
		rule.Position = UDim2.fromOffset(0, top + rowHeight + 6)
		rule.Size = UDim2.new(1, 0, 0, RULE_HEIGHT)
		local small = width < 700
		local barLeft = if small then 180 else 260
		played.TextSize, playedWords.TextSize = if small then 28 else 44, if small then 13 else 18
		playedWords.Position = UDim2.fromOffset(if small then 34 else 52, if small then 4 else 6)
		progress.frame.Position = UDim2.new(0, barLeft, 0.5, 0)
		progress.frame.Size = UDim2.new(1, -barLeft - rewardsTimer.AbsoluteSize.X - 16, 0, if small then 12 else 18)
		contractLayout.CellSize = UDim2.new(1 / 3, -11, 1, 0)
	end
	rewardsPage:GetPropertyChangedSignal("AbsoluteSize"):Connect(layOut)
	rewardsTimer:GetPropertyChangedSignal("AbsoluteSize"):Connect(layOut)
	layOut()

	local function refresh()
		menu.update(true)
		local held = player:GetAttribute("Scrap")
		scrap.Text = `SCRAP {UiText.number(if typeof(held) == "number" then held else 0)}`
		local now = workspace:GetServerTimeNow()
		local day = now // Contracts.DAY
		local isCurrent = player:GetAttribute("ContractDay") == day
		-- A dot on Contracts until the player has looked at today's three.
		if menu.isShown() and openTab == TABS[2] then
			seenDay = day
		end
		ShopUi.markNew(tabs[TABS[2]], seenDay ~= day and openTab ~= TABS[2])
		if not menu.isShown() then
			return
		end
		local left = `New in <b>{UiText.clock((day + 1) * Contracts.DAY - now)}</b>`
		rewardsTimer.Text, contractsTimer.Text = left, left

		local value = if isCurrent then player:GetAttribute("MatchesToday") else nil
		local count = if typeof(value) == "number" then value else 0
		local nextOne = MatchRewards.nextOne(count)
		played.Text = tostring(count)
		playedWords.Text = `/ {last.matches} matches today`
		progress.set(UiText.share(math.min(count, last.matches), last.matches), colors.rust)
		for _, item in cards do
			local isEarned = count >= item.reward.matches
			local isNext = nextOne == item.reward
			item.tick.Visible = isEarned
			item.more.Visible = isNext
			item.more.Text = if nextOne then `{nextOne.matches - count} MORE!` else ""
			local best = item.best
			if best then
				best.Visible = not isNext and not isEarned
			end
			if not item.best then
				fill(item.card, if isEarned then EARNED_FILL else CARD_FILL)
			end
			-- The best one glows gold until it is earned, as the top grades do in the shop.
			local glows = isNext or (item.best ~= nil and not isEarned)
			item.stroke.Color = if glows then colors.rust else colors.line
			item.stroke.Thickness = if isNext then 5 elseif glows then 4 else 3
			item.match.TextColor3 = if isNext then colors.rust elseif isEarned then colors.good else colors.dim
		end
		if nextOne then
			local more = nextOne.matches - count
			local unit = if more == 1 then "match" else "matches"
			nextLine.Text = `Next: <b><font color="#ffc93c">{MatchRewards.describe(nextOne)}</font></b> after `
				.. `<b><font color="#f7941d">{more} more {unit}</font></b>`
		else
			nextLine.Text = "All of today's rewards earned. New ones at midnight UTC."
		end

		local finished = 0
		for order, item in Contracts.on(day) do
			local saved = if isCurrent then player:GetAttribute(`Contract{item.id}`) else nil
			local have = math.min(if typeof(saved) == "number" then saved else 0, item.goal)
			local isDone = have == item.goal
			finished += if isDone then 1 else 0
			local card = contractCards[order]
			card.name.Text = item.name
			card.bar.set(UiText.share(have, item.goal), colors.rust)
			card.count.Text =
				`{UiText.number(have)} / {UiText.number(item.goal)}  <font color="#a7b0bc">{Achievements.FEATS[item.feat]}</font>`
			card.tick.Visible = isDone
		end
		done.Text = tostring(finished)
	end
	menu.toggle.Activated:Connect(function()
		menu.show()
		refresh()
	end)
	menu.close.Activated:Connect(function()
		menu.hide()
		refresh()
	end)
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return ContractScreen
