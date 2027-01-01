--!strict
-- The Daily window: a new player's first steps until they are done, today's rewards for matches and for time played, and
-- today's three contracts, each on a tab, in the shop's look. Built to the frames in docs/screens/daily/.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Achievements = require(Shared:WaitForChild("Achievements"))
local Contracts = require(Shared:WaitForChild("Contracts"))
local DailyFit = require(Shared:WaitForChild("DailyFit"))
local FirstSteps = require(Shared:WaitForChild("FirstSteps"))
local MatchRewards = require(Shared:WaitForChild("MatchRewards"))
local ScreenColors = require(Shared:WaitForChild("ScreenColors"))
local TimeRewards = require(Shared:WaitForChild("TimeRewards"))
local UiText = require(Shared:WaitForChild("UiText"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local OfferArt = require(script.Parent:WaitForChild("OfferArt"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))

local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
local UiImages = require(script.Parent:WaitForChild("UiImages"))
local ContractScreen = {}

local REFRESH_EVERY = 0.2
local STEPS, MATCHES, TIME, CONTRACTS = "First steps", "Matches", "Time played", "Contracts"
local TABS = { STEPS, MATCHES, TIME, CONTRACTS }
local colors = ShopUi.colors
-- The 10th reward is the last of the day, so it is bigger, purple and glows (rarity that gets louder).
local BEST_FILL = { Color3.fromHex("#7a4dff"), Color3.fromHex("#3f1fa8") }
local CARD_FILL = { Color3.fromHex(ScreenColors.looks.Plain.color), colors.plate }
local EARNED_FILL = { colors.plate, colors.steel }
local TOP_HEIGHT, LABEL_HEIGHT, RULE_HEIGHT, FOOT_HEIGHT = 56, 26, 22, 30
-- The room below what comes next, and how much of the hangar shows through the window. The bright parts of the hangar
-- made small text hard to read through the shop's clearer one.
local FOOT_GAP, FADE = 6, 0.06
local LEAST_TEXT = ShopUi.text(11)
-- The room between the things in the heading, and how tall the Scrap's panel is there.
local HEAD_GAP, SCRAP_HEIGHT = 8, ShopUi.pick(30, 24)
-- How much lower the Scrap sits where the name stands over it.
local STACKED_SCRAP = 12
-- The strip with the week's Warden Crate, in the color of its best grade.
local WEEK_WIDTH, WARDEN_COLOR = 480, Color3.fromHex("#c77dff")
-- The room at the sides of a page, and on an upright phone. There the rule under the cards takes two lines.
local PAGE_SIDES, PAGE_SIDES_SLIM, RULE_HEIGHT_SLIM = 20, 10, 40
-- A shorter progress bar than this says nothing, so it hides.
local LEAST_BAR = 60
-- The gaps between a new player's first steps, and the least height of one before the page scrolls.
local STEP_GAP, LEAST_STEP = 10, 76
-- Where the middle of a reward's picture is on its card. On a card narrower than SMALL_CARD it moves up for the text.
-- Its tick is smaller too, as in the phone frame.
local ICON_Y, ICON_Y_SMALL, SMALL_CARD, SMALL_TICK = 0.4, 0.32, 64, 0.7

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
	TvScale.limit(limit, label.TextSize, LEAST_TEXT)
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
	mark.TextColor3 = colors.ink
	mark.ZIndex = 3
	disc.Parent = parent
	return disc
end

-- One reward of a row. `at` is the match or the minute that earns it.
type Step = { at: number, scrap: number?, crate: string? }

-- The three crate rewards share their model with the opening scene.
local function icon(parent: Instance, reward: Step): GuiObject
	if reward.crate then
		local view = Instance.new("ViewportFrame")
		view.Name = "RewardCrate"
		view.BackgroundTransparency = 1
		view.AnchorPoint = Vector2.new(0.5, 0.5)
		view.Position = UDim2.fromScale(0.5, ICON_Y)
		view.Size = UDim2.fromScale(0.87, 0.58)
		view.Parent = parent
		PartPreview.crate(view, reward.crate)
		return view
	end
	return OfferArt.picture(
		parent,
		UiImages.scrapReward(reward.scrap or 0),
		UDim2.fromScale(0.5, ICON_Y),
		0.72,
		Enum.SizeConstraint.RelativeXX
	)
end

type Card = {
	holder: Frame,
	card: Frame,
	icon: GuiObject,
	stroke: UIStroke,
	tick: Frame,
	tickScale: UIScale,
	more: TextLabel,
	best: TextLabel?,
	match: TextLabel,
	reward: Step,
}

-- One reward: a tall card with its icon and what it gives, and underneath the match or time that earns it.
local function rewardCard(parent: Instance, reward: Step, name: string, isBest: boolean): Card
	local holder = Instance.new("Frame")
	holder.BackgroundTransparency = 1
	holder.LayoutOrder = reward.at
	holder.Parent = parent
	local card = ShopUi.panel(holder)
	card.AnchorPoint = Vector2.new(0.5, 1)
	card.Position = UDim2.new(0.5, 0, 1, -LABEL_HEIGHT)
	fill(card, if isBest then BEST_FILL else CARD_FILL)
	local stroke = card:FindFirstChildOfClass("UIStroke") :: UIStroke
	local picture = icon(card, reward)
	local gives = ShopUi.label(card, "", ShopUi.pick(16, 14), ShopUi.fonts.number)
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
		unit.Position = UDim2.new(0, 0, 1, -8)
		unit.Size = UDim2.new(1, 0, 0, 20)
		unit.TextXAlignment = Enum.TextXAlignment.Center
		unit.TextColor3 = colors.dim
	else
		gives.Text = MatchRewards.describe(reward)
		gives.FontFace = ShopUi.fonts.title
		gives.TextSize = ShopUi.text(ShopUi.pick(15, 12))
	end
	shrink(gives)
	local more = pill(card, "", colors.on, colors.ink, 13)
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
	local match = ShopUi.label(holder, string.upper(name), ShopUi.pick(15, 12), ShopUi.fonts.title)
	match.AnchorPoint = Vector2.new(0, 1)
	match.Position = UDim2.fromScale(0, 1)
	match.Size = UDim2.new(1, 0, 0, LABEL_HEIGHT - 4)
	match.TextXAlignment = Enum.TextXAlignment.Center
	shrink(match)
	local disc = tick(card)
	local tickScale = Instance.new("UIScale")
	tickScale.Parent = disc
	return {
		holder = holder,
		card = card,
		icon = picture,
		stroke = stroke,
		tick = disc,
		tickScale = tickScale,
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
	local count = ShopUi.label(top, "0", ShopUi.pick(24, 20), ShopUi.fonts.number)
	count.Size = UDim2.new(0, 60, 1, 0)
	count.TextWrapped = false
	local words = ShopUi.label(top, "", ShopUi.pick(16, 13), ShopUi.fonts.title)
	words.Position = UDim2.fromOffset(ShopUi.pick(24, 20), 3)
	words.Size = UDim2.new(0, 200, 1, -3)
	words.TextColor3 = colors.dim
	words.TextWrapped = false
	local timer = pill(top, "", colors.well, colors.head, 13)
	timer.AnchorPoint = Vector2.new(1, 0.5)
	timer.Position = UDim2.fromScale(1, 0.5)
	timer.RichText = true
	return count, words, top, timer
end

-- What a row of rewards says, for matches or for minutes. `name` stands under a card, `tag` on the next one, and
-- `away` says how far off that is.
type Words = {
	steps: { Step },
	unit: string,
	name: (at: number) -> string,
	tag: (left: number) -> string,
	away: (left: number) -> string,
	rule: string,
	-- What still comes once every card is earned, if anything does.
	after: ((count: number) -> Step)?,
	-- Shows the fights toward the week's Warden Crate too.
	hasWeek: boolean,
}
type RewardRow = {
	timer: TextLabel,
	layOut: (width: number, room: number, lines: number, ruleHeight: number, sides: number) -> (),
	refresh: (count: number) -> (),
}

local function nextStep(steps: { Step }, count: number): Step?
	for _, step in steps do
		if step.at > count then
			return step
		end
	end
	return nil
end

-- A page with the day's count and a bar, all the rewards as cards, and what comes next, which never scrolls away.
local function rewardRow(scroll: ScrollingFrame, page: Frame, words: Words): RewardRow
	local footer = Instance.new("Frame")
	footer.BackgroundTransparency = 1
	footer.AnchorPoint = Vector2.new(0, 1)
	footer.Parent = scroll.Parent
	local function matchTab()
		footer.Visible = scroll.Visible
	end
	scroll:GetPropertyChangedSignal("Visible"):Connect(matchTab)
	matchTab()
	local played, playedWords, top, timer = topLine(page)
	local progress = ShopUi.bar(top, colors.meter)
	progress.frame.AnchorPoint = Vector2.new(0, 0.5)
	progress.frame.Position = UDim2.new(0, 260, 0.5, 0)
	-- The second line is only for upright phones.
	local rows: { Frame }, rowLayouts: { UIListLayout } = {}, {}
	for line = 1, 2 do
		local row = Instance.new("Frame")
		row.BackgroundTransparency = 1
		row.Parent = page
		local rowLayout = ShopUi.list(row, 12, true)
		rowLayout.HorizontalAlignment = Enum.HorizontalAlignment.Center
		rowLayout.VerticalAlignment = Enum.VerticalAlignment.Bottom
		rows[line], rowLayouts[line] = row, rowLayout
	end
	local last = words.steps[#words.steps]
	local cards: { Card } = {}
	for order, reward in words.steps do
		cards[order] = rewardCard(rows[1], reward, words.name(reward.at), reward == last)
	end
	local rule = ShopUi.label(page, words.rule, 14)
	rule.TextXAlignment = Enum.TextXAlignment.Center
	rule.TextColor3 = colors.dim
	shrink(rule)
	local nextLine = ShopUi.label(footer, "", 16)
	nextLine.AnchorPoint = Vector2.new(0, 1)
	nextLine.Position = UDim2.fromScale(0, 1)
	nextLine.Size = UDim2.new(1, 0, 0, FOOT_HEIGHT)
	nextLine.RichText = true
	shrink(nextLine)

	local week: Frame? = nil
	local weekBar: ShopUi.Bar? = nil
	local weekCount: TextLabel? = nil
	if words.hasWeek then
		local box = Instance.new("Frame")
		box.AnchorPoint = Vector2.new(1, 1)
		box.Position = UDim2.fromScale(1, 1)
		box.BackgroundColor3 = colors.well
		box.BorderSizePixel = 0
		box.Parent = footer
		ShopUi.pad(box, 12, 0)
		local name = ShopUi.label(box, "WEEKLY WARDEN CRATE", 16, ShopUi.fonts.title)
		name.Size = UDim2.fromScale(0.42, 1)
		shrink(name)
		local bar = ShopUi.bar(box, WARDEN_COLOR)
		bar.frame.AnchorPoint = Vector2.new(0, 0.5)
		bar.frame.Position = UDim2.fromScale(0.45, 0.5)
		bar.frame.Size = UDim2.new(0.3, 0, 0, 10)
		local count = ShopUi.label(box, "", 16, ShopUi.fonts.number)
		count.AnchorPoint = Vector2.new(1, 0)
		count.Position = UDim2.fromScale(1, 0)
		count.Size = UDim2.fromScale(0.23, 1)
		count.TextXAlignment = Enum.TextXAlignment.Right
		shrink(count)
		week, weekBar, weekCount = box, bar, count
	end

	-- Sizes the cards to the page.
	local function layOut(width: number, room: number, lines: number, ruleHeight: number, sides: number)
		-- On an upright phone the week stands below the line that says what is next.
		local isStacked = week ~= nil and lines > 1
		local foot = if isStacked then 2 * FOOT_HEIGHT + 4 else FOOT_HEIGHT
		if week then
			local boxWidth = if isStacked then width else math.min(WEEK_WIDTH, width * 0.58)
			week.Size = UDim2.fromOffset(boxWidth, FOOT_HEIGHT)
			nextLine.Position = UDim2.new(0, 0, 1, FOOT_HEIGHT - foot)
			nextLine.Size = UDim2.fromOffset(if isStacked then width else width - boxWidth - 12, FOOT_HEIGHT)
		end
		local fit = DailyFit.rewards(room, lines, ruleHeight, foot + FOOT_GAP)
		footer.Position = UDim2.new(0, sides, 1, -FOOT_GAP)
		footer.Size = UDim2.fromOffset(width, foot)
		scroll.Size = UDim2.new(1, 0, 1, -ShopUi.TABS_HEIGHT - foot - FOOT_GAP)
		page.Size, scroll.CanvasSize = UDim2.new(1, 0, 0, fit.content + 6), UDim2.fromOffset(0, fit.content + 6)
		top.Size = UDim2.new(1, 0, 0, fit.top)
		local free = fit.cards
		local perLine = math.ceil(#cards / lines)
		local cardWidth, gap = DailyFit.cards(width, free / lines - LABEL_HEIGHT - 18, perLine)
		local cardHeight = math.floor(cardWidth * DailyFit.TALL)
		local isSmall = cardWidth < SMALL_CARD
		for order, item in cards do
			local scale = if item.best then DailyFit.BEST else 1
			local w, h = math.floor(cardWidth * scale), math.floor(cardHeight * scale)
			item.holder.Size = UDim2.fromOffset(w + DailyFit.EDGE, h + LABEL_HEIGHT + 14)
			item.holder.Parent = rows[math.ceil(order / perLine)]
			item.card.Size = UDim2.fromOffset(w, h)
			item.tickScale.Scale = if isSmall then SMALL_TICK else 1
			item.icon.Position = UDim2.fromScale(0.5, if isSmall then ICON_Y_SMALL else ICON_Y)
		end
		local rowHeight = math.floor(cardHeight * DailyFit.BEST) + LABEL_HEIGHT + 14
		local start = fit.top + math.max(4, (free - lines * rowHeight) // 2)
		for line, row in rows do
			row.Visible = line <= lines
			row.Position = UDim2.fromOffset(0, start + (line - 1) * rowHeight)
			row.Size = UDim2.new(1, 0, 0, rowHeight)
			rowLayouts[line].Padding = UDim.new(0, gap)
		end
		rule.Position = UDim2.fromOffset(0, start + lines * rowHeight + 6)
		rule.Size = UDim2.new(1, 0, 0, ruleHeight)

		local small = width < 700
		local barLeft = if small then 180 else 260
		playedWords.Position = UDim2.fromOffset(played.TextBounds.X / TvScale.now() + 8, if small then 2 else 3)
		local barWidth = width - barLeft - TvScale.size(timer).X - 16
		progress.frame.Visible = barWidth >= LEAST_BAR
		progress.frame.Position = UDim2.new(0, barLeft, 0.5, 0)
		progress.frame.Size = UDim2.fromOffset(barWidth, if small then 12 else 18)
	end
	local function refresh(count: number)
		local nextOne = nextStep(words.steps, count) or (if words.after then words.after(count) else nil)
		-- The count runs to the last card, and past it to what comes next.
		local toward = math.max(last.at, if nextOne then nextOne.at else 0)
		played.Text = tostring(count)
		playedWords.Text = `/ {toward} {words.unit} today`
		playedWords.Position = UDim2.fromOffset(played.TextBounds.X / TvScale.now() + 8, playedWords.Position.Y.Offset)
		progress.set(UiText.share(math.min(count, toward), toward), colors.meter)
		for _, item in cards do
			local isEarned = count >= item.reward.at
			local isNext = nextOne == item.reward
			item.tick.Visible = isEarned
			item.more.Visible = isNext
			item.more.Text = if nextOne then words.tag(nextOne.at - count) else ""
			local best = item.best
			if best then
				best.Visible = not isNext and not isEarned
			end
			if not item.best then
				fill(item.card, if isEarned then EARNED_FILL else CARD_FILL)
			end
			-- The best one glows purple until it is earned. In gold it looked like the next one.
			local glows = isNext or (item.best ~= nil and not isEarned)
			item.stroke.Color = if isNext then colors.head elseif glows then WARDEN_COLOR else colors.line
			item.stroke.Thickness = if glows then 2 else 1
			item.match.TextColor3 = if isNext then colors.head elseif isEarned then colors.good else colors.dim
		end
		if weekBar and weekCount then
			local player = Players.LocalPlayer
			local fights, goal = player:GetAttribute("WardenFights"), player:GetAttribute("WardenGoal")
			if type(fights) == "number" and type(goal) == "number" then
				weekBar.set(UiText.share(fights, goal), WARDEN_COLOR)
				weekCount.Text = if fights >= goal then "DONE" else `{fights} / {goal} fights`
			end
		end
		if nextOne then
			nextLine.Text = `Next: <b><font color="#ffc93c">{MatchRewards.describe(nextOne)}</font></b> `
				.. words.away(nextOne.at - count)
		else
			nextLine.Text = "All of today's rewards earned. New ones at midnight UTC."
		end
	end
	return { timer = timer, layOut = layOut, refresh = refresh }
end

type Page = { layOut: (width: number, room: number, isSlim: boolean) -> (), refresh: () -> boolean }

-- A new player's six jobs as cards, with the next one marked. `refresh` returns whether any is left.
local function stepsPage(scroll: ScrollingFrame, page: Frame): Page
	local done, words, top, timer = topLine(page)
	timer:Destroy()
	words.Text = `/ {#FirstSteps.list} done`
	local grid = Instance.new("Frame")
	grid.BackgroundTransparency = 1
	grid.Parent = page
	local cells = Instance.new("UIGridLayout")
	cells.SortOrder = Enum.SortOrder.LayoutOrder
	cells.CellPadding = UDim2.fromOffset(STEP_GAP, STEP_GAP)
	cells.Parent = grid
	type StepCard = { card: Frame, stroke: UIStroke, name: TextLabel, how: TextLabel, tick: Frame, nextTag: TextLabel }
	local cards: { [string]: StepCard } = {}
	for order, step in FirstSteps.list do
		local card = ShopUi.panel(grid)
		card.LayoutOrder = order
		ShopUi.pad(card, 14, 8)
		local name = ShopUi.label(card, string.upper(step.name), ShopUi.pick(16, 13), ShopUi.fonts.title)
		name.Size = UDim2.new(1, -64, 0, 26)
		ShopUi.outline(name)
		shrink(name)
		local how = ShopUi.label(card, step.how, ShopUi.pick(13, 11))
		how.Position = UDim2.fromOffset(0, 26)
		how.Size = UDim2.new(1, 0, 0, ShopUi.text(ShopUi.pick(13, 11)))
		how.TextColor3 = colors.dim
		shrink(how)
		local gives =
			ShopUi.label(card, string.upper(MatchRewards.describe(step)), ShopUi.pick(14, 12), ShopUi.fonts.title)
		gives.AnchorPoint = Vector2.new(0, 1)
		gives.Position = UDim2.fromScale(0, 1)
		gives.Size = UDim2.new(1, 0, 0, 20)
		gives.TextColor3 = Color3.new(1, 1, 1)
		shrink(gives)
		if step.scrap then
			ShopUi.writePrice(gives, gives.Text)
		end
		local nextTag = pill(card, "NEXT", colors.on, colors.ink, 13)
		nextTag.AnchorPoint = Vector2.new(1, 0)
		nextTag.Position = UDim2.fromScale(1, 0)
		local disc = tick(card)
		disc.Position = UDim2.fromScale(1, 0)
		cards[step.id] = {
			card = card,
			stroke = card:FindFirstChildOfClass("UIStroke") :: UIStroke,
			name = name,
			how = how,
			tick = disc,
			nextTag = nextTag,
		}
	end
	local rule = ShopUi.label(page, "Any order, no time limit. Rewards arrive on their own.", 14)
	rule.TextXAlignment = Enum.TextXAlignment.Center
	rule.TextColor3 = colors.dim
	shrink(rule)
	return {
		layOut = function(width: number, room: number, isSlim: boolean)
			local across = if isSlim then 1 else 3
			local down = math.ceil(#FirstSteps.list / across)
			local isShort = room < DailyFit.LEAST_HEIGHT or isSlim
			local head = if isShort then 34 else TOP_HEIGHT
			local free = room - head - 6 - RULE_HEIGHT - 6
			local tall = math.max(LEAST_STEP, (free - (down - 1) * STEP_GAP) // down)
			local wide = (width - (across - 1) * STEP_GAP) // across
			local gridHeight = down * tall + (down - 1) * STEP_GAP
			words.Position = UDim2.fromOffset(done.TextBounds.X / TvScale.now() + 8, if isShort then 2 else 3)
			top.Size = UDim2.new(1, 0, 0, head)
			grid.Position = UDim2.fromOffset(0, head + 6)
			grid.Size = UDim2.fromOffset(width, gridHeight)
			cells.CellSize = TvScale.cell(wide, tall)
			rule.Position = UDim2.fromOffset(0, head + 6 + gridHeight + 6)
			rule.Size = UDim2.new(1, 0, 0, RULE_HEIGHT)
			local content = head + 6 + gridHeight + 6 + RULE_HEIGHT + 12
			page.Size, scroll.CanvasSize = UDim2.new(1, 0, 0, content), UDim2.fromOffset(0, content)
			scroll.Size = UDim2.new(1, 0, 1, -ShopUi.TABS_HEIGHT)
		end,
		refresh = function(): boolean
			local player = Players.LocalPlayer
			local function isDone(id: string): boolean
				return player:GetAttribute(FirstSteps.key(id)) ~= nil
			end
			local count, following = FirstSteps.progress(isDone)
			done.Text = tostring(count)
			local state = ReplicatedStorage:FindFirstChild("MatchState")
			local hasYard = state ~= nil and state:GetAttribute("HasYard") == true
			for _, step in FirstSteps.list do
				cards[step.id].how.Text = if hasYard then step.yardHow or step.how else step.how
			end
			for id, item in cards do
				local isNext = following ~= nil and following.id == id
				item.tick.Visible, item.nextTag.Visible = isDone(id), isNext
				fill(item.card, if isDone(id) then EARNED_FILL else CARD_FILL)
				item.stroke.Color = if isNext then colors.head else colors.line
				item.stroke.Thickness = if isNext then 2 else 1
			end
			return following ~= nil
		end,
	}
end

local MATCH_WORDS: Words = {
	steps = {},
	unit = "matches",
	name = function(at)
		return `Match {at}`
	end,
	tag = function(left)
		return `{left} MORE!`
	end,
	away = function(left)
		return `after <b><font color="#ffffff">{left} more {if left == 1 then "match" else "matches"}</font></b>`
	end,
	rule = "Only matches where you deal damage count. After the 10th, every 5th gives 500 Scrap.",
	after = function(count)
		local reward = MatchRewards.nextOne(count)
		return { at = reward.matches, scrap = reward.scrap }
	end,
	hasWeek = true,
}
for _, reward in MatchRewards.list do
	table.insert(MATCH_WORDS.steps, { at = reward.matches, scrap = reward.scrap, crate = reward.crate })
end
local TIME_WORDS: Words = {
	steps = {},
	unit = "minutes",
	name = function(at)
		return `{at} min`
	end,
	tag = function(left)
		return `{left} MIN LEFT`
	end,
	away = function(left)
		return `in <b><font color="#ffffff">{left} {if left == 1 then "minute" else "minutes"}</font></b>`
	end,
	rule = "Counts in the hangar, the builder and in fights. It pauses when you step away. Rewards arrive on their own.",
	hasWeek = false,
}
for _, reward in TimeRewards.list do
	table.insert(TIME_WORDS.steps, { at = reward.minutes, scrap = reward.scrap, crate = reward.crate })
end

function ContractScreen.start()
	local player = Players.LocalPlayer
	local menu = HangarMenu.create("Daily", -1, true, true)
	local scrap, writeScrap = ShopUi.scrapPill(menu.window.header)
	scrap.AnchorPoint = Vector2.new(1, 0.5)
	scrap.Size = UDim2.fromOffset(0, SCRAP_HEIGHT)
	menu.panel.Position = UDim2.fromOffset(0, ShopUi.TABS_HEIGHT)
	menu.panel.Size = UDim2.new(1, 0, 1, -ShopUi.TABS_HEIGHT)
	local tabs = ShopUi.tabs(menu.window.body, TABS)
	local subtitle = ShopUi.label(menu.window.header, "", 13)
	subtitle.Size = UDim2.new(0.4, 0, 1, -2)
	subtitle.TextColor3 = colors.dim
	subtitle.TextWrapped = false
	subtitle.TextTruncate = Enum.TextTruncate.AtEnd

	-- Each tab is one page that fills the window. It only scrolls on a short screen.
	local function page(): (ScrollingFrame, Frame, UIPadding)
		local scroll = Instance.new("ScrollingFrame")
		scroll.Selectable = false
		scroll.BackgroundTransparency = 1
		scroll.BorderSizePixel = 0
		scroll.CanvasSize = UDim2.new()
		scroll.ScrollingDirection = Enum.ScrollingDirection.Y
		scroll.ScrollBarThickness = 6
		scroll.ScrollBarImageColor3 = colors.dim
		scroll.Position = UDim2.fromOffset(0, ShopUi.TABS_HEIGHT)
		scroll.Size = UDim2.new(1, 0, 1, -ShopUi.TABS_HEIGHT)
		scroll.Parent = menu.window.body
		local frame = Instance.new("Frame")
		frame.BackgroundTransparency = 1
		local sides = Instance.new("UIPadding")
		sides.PaddingTop, sides.PaddingBottom = UDim.new(0, 6), UDim.new(0, 6)
		sides.Parent = frame
		frame.Parent = scroll
		return scroll, frame, sides
	end
	-- The heading lies beside Roblox's own buttons, so the line under the name starts after it, and the Scrap stands
	-- left of the close button.
	local title, close = menu.window.title, menu.close
	local titleWidth = ShopUi.textWidth(title.Text, title.FontFace, title.TextSize) or title.TextSize * 3
	local function placeHead()
		subtitle.Position = UDim2.fromOffset(title.Position.X.Offset + titleWidth + HEAD_GAP, 0)
		local at = close.Position
		local right = at.X.Offset - close.Size.X.Offset - HEAD_GAP
		-- A small phone has no room for the name beside the Scrap, so there the name stands over it, as in the shop.
		local held = player:GetAttribute("Scrap")
		local most = ShopUi.scrapWidth(if typeof(held) == "number" then held else 0)
		local starts = TvScale.size(menu.window.frame).X + right - most
		local isStacked = title.Position.X.Offset + titleWidth + HEAD_GAP > starts
		title.TextYAlignment = if isStacked then Enum.TextYAlignment.Top else Enum.TextYAlignment.Center
		scrap.Position = UDim2.new(at.X.Scale, right, at.Y.Scale, at.Y.Offset + if isStacked then STACKED_SCRAP else 0)
	end
	title:GetPropertyChangedSignal("Position"):Connect(placeHead)
	close:GetPropertyChangedSignal("Position"):Connect(placeHead)
	menu.window.frame:GetPropertyChangedSignal("AbsoluteSize"):Connect(placeHead)
	placeHead()
	menu.panel.Visible = false
	menu.window.frame.BackgroundTransparency = FADE
	local stepsScroll, stepsFrame, stepsSides = page()
	local matchScroll, matchPage, matchSides = page()
	local timeScroll, timePage, timeSides = page()
	local contractsScroll, contractsPage, contractsSides = page()

	local steps = stepsPage(stepsScroll, stepsFrame)
	-- Only while a job is left, and not before the save has loaded.
	local hasSteps = false
	tabs[STEPS].Visible = false
	local matches, minutes = rewardRow(matchScroll, matchPage, MATCH_WORDS), rewardRow(timeScroll, timePage, TIME_WORDS)

	-- Contracts.
	local done, doneWords, _, contractsTimer = topLine(contractsPage)
	doneWords.Text = "/ 3 done today"
	local contractRow = Instance.new("Frame")
	contractRow.BackgroundTransparency = 1
	contractRow.Position = UDim2.fromOffset(0, TOP_HEIGHT + 6)
	contractRow.Parent = contractsPage
	local contractLayout = Instance.new("UIGridLayout")
	contractLayout.SortOrder = Enum.SortOrder.LayoutOrder
	contractLayout.Parent = contractRow
	type ContractCard = { tier: TextLabel, name: TextLabel, bar: ShopUi.Bar, count: TextLabel, tick: Frame }
	local contractCards: { ContractCard } = {}
	for order, tierName in { "Easy", "Medium", "Hard" } do
		local card = ShopUi.panel(contractRow)
		card.LayoutOrder = order
		fill(card, CARD_FILL)
		ShopUi.pad(card, 16, 14)
		local tier = pill(card, tierName, colors.well, colors.head, 13)
		local name = ShopUi.label(card, "", ShopUi.pick(16, 13), ShopUi.fonts.title)
		name.Position = UDim2.fromOffset(0, 30)
		name.Size = UDim2.new(1, -30, 0, 54)
		name.TextYAlignment = Enum.TextYAlignment.Top
		ShopUi.outline(name)
		ShopUi.fitText(name, 11)
		local bar = ShopUi.bar(card, colors.meter)
		bar.frame.Position = UDim2.fromOffset(0, 90)
		bar.frame.Size = UDim2.new(1, 0, 0, 16)
		local count = ShopUi.label(card, "", 13, ShopUi.fonts.number)
		count.Position = UDim2.fromOffset(0, 112)
		count.Size = UDim2.new(1, 0, 0, 20)
		count.RichText = true
		shrink(count)
		local gives = ShopUi.label(card, "Gives  <b>Rustbox</b>", 13)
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
	contractRule.TextXAlignment = Enum.TextXAlignment.Center
	contractRule.TextColor3 = colors.dim
	shrink(contractRule)

	local openTab = MATCHES
	local seenDay = -1
	local function pick(name: string)
		openTab = name
		for other, tab in tabs do
			ShopUi.pickTab(tab, other == name)
		end
		stepsScroll.Visible = name == STEPS
		matchScroll.Visible = name == MATCHES
		timeScroll.Visible = name == TIME
		contractsScroll.Visible = name == CONTRACTS
		subtitle.Text = if name == CONTRACTS
			then "Three jobs, three crates"
			elseif name == STEPS then "Six jobs to get you going"
			else "Play more, get more"
	end
	for name, tab in tabs do
		tab.Activated:Connect(function()
			pick(name)
		end)
	end
	pick(openTab)

	-- A controller goes through the tabs with the two buttons at its top edge, as console games do.
	local function step(by: number)
		local at = table.find(TABS, openTab) or 1
		repeat
			at = (at - 1 + by) % #TABS + 1
		until TABS[at] ~= STEPS or hasSteps
		pick(TABS[at])
	end
	Pad.tabs(menu.window.frame, step)
	local tabRow = menu.window.body:FindFirstChild("Tabs")
	if tabRow then
		for at, code in { Enum.KeyCode.ButtonL1, Enum.KeyCode.ButtonR1 } do
			local key = ShopUi.key(tabRow, "", 22)
			key.LayoutOrder = if at == 1 then 0 else #TABS + 1
			KeyNames.follow(key, function()
				key.Text = KeyNames.pad(code)
				key.Visible = KeyNames.onPad()
			end)
		end
	end

	-- Sizes both pages and the reward cards to the window. The tabs start where the rows below them start.
	local function layOut()
		local area = TvScale.size(menu.window.body)
		local outside, room = area.X, area.Y - ShopUi.TABS_HEIGHT - 12
		local lines = DailyFit.lines(outside - 2 * PAGE_SIDES, #MatchRewards.list)
		local isSlim = lines > 1
		local sides = if isSlim then PAGE_SIDES_SLIM else PAGE_SIDES
		for _, item in { stepsSides, matchSides, timeSides, contractsSides } do
			item.PaddingLeft, item.PaddingRight = UDim.new(0, sides), UDim.new(0, sides)
		end
		local width = outside - 2 * sides
		if tabRow and tabRow:IsA("ScrollingFrame") then
			tabRow.Position, tabRow.Size = UDim2.fromOffset(sides, 0), UDim2.fromOffset(width, ShopUi.TABS_HEIGHT)
		end
		ShopUi.fitTabs(tabs, width)
		local ruleHeight = if isSlim then RULE_HEIGHT_SLIM else RULE_HEIGHT
		local tall = math.max(room, if isSlim then DailyFit.LEAST_CONTRACTS else DailyFit.LEAST_HEIGHT)
		steps.layOut(width, room, isSlim)
		matches.layOut(width, room, lines, ruleHeight, sides)
		minutes.layOut(width, room, lines, ruleHeight, sides)
		contractsPage.Size, contractsScroll.CanvasSize = UDim2.new(1, 0, 0, tall + 12), UDim2.fromOffset(0, tall + 12)

		contractRule.Size = UDim2.new(1, 0, 0, ruleHeight)

		-- The Scrap takes that place in the heading of an upright phone.
		subtitle.Visible = not isSlim
		contractRow.Size = UDim2.new(1, 0, 1, -(TOP_HEIGHT + 6 + ruleHeight + 8))
		contractLayout.CellPadding = if isSlim then UDim2.fromOffset(0, 10) else UDim2.fromOffset(16, 0)
		contractLayout.CellSize = if isSlim then UDim2.new(1, 0, 1 / 3, -7) else UDim2.new(1 / 3, -11, 1, 0)
	end
	menu.window.body:GetPropertyChangedSignal("AbsoluteSize"):Connect(layOut)
	matches.timer:GetPropertyChangedSignal("AbsoluteSize"):Connect(layOut)
	layOut()

	local function refresh()
		menu.update(true)
		local held = player:GetAttribute("Scrap")
		writeScrap(if typeof(held) == "number" then held else 0)
		placeHead()
		local now = workspace:GetServerTimeNow()
		local day = now // Contracts.DAY
		local isCurrent = player:GetAttribute("ContractDay") == day
		-- A dot on Contracts until the player has looked at today's three.
		if menu.isShown() and openTab == CONTRACTS then
			seenDay = day
		end
		ShopUi.markNew(tabs[CONTRACTS], seenDay ~= day and openTab ~= CONTRACTS)
		-- The DAILY button shows it too, or a player would never know to look inside.
		HangarMenu.dot(menu.toggle, seenDay ~= day)
		local function today(name: string): number
			local value = if isCurrent then player:GetAttribute(name) else nil
			return if typeof(value) == "number" then value else 0
		end
		-- The window starts on the first steps, and that tab goes away once the last one is done and it is closed.
		local isLeft = steps.refresh() and held ~= nil
		if isLeft and not hasSteps then
			hasSteps = true
			tabs[STEPS].Visible = true
			layOut()
			pick(STEPS)
		elseif hasSteps and not isLeft and not menu.isShown() then
			hasSteps = false
			tabs[STEPS].Visible = false
			layOut()
			pick(MATCHES)
		end
		local played = today("MatchesToday")
		HangarMenu.note(menu.toggle, `{played}/{MatchRewards.goal(played)}`, colors.bone)
		if not menu.isShown() then
			return
		end
		local left = `New in <b>{UiText.clock((day + 1) * Contracts.DAY - now)}</b>`
		matches.timer.Text, minutes.timer.Text, contractsTimer.Text = left, left, left
		matches.refresh(today("MatchesToday"))
		minutes.refresh(today("SecondsToday") // 60)

		local finished = 0
		for order, item in Contracts.on(day) do
			local saved = if isCurrent then player:GetAttribute(`Contract{item.id}`) else nil
			local have = math.min(if typeof(saved) == "number" then saved else 0, item.goal)
			local isDone = have == item.goal
			finished += if isDone then 1 else 0
			local card = contractCards[order]
			card.name.Text = item.name
			card.bar.set(UiText.share(have, item.goal), colors.meter)
			card.count.Text =
				`{UiText.number(have)} / {UiText.number(item.goal)}  <font color="#a7b0bc">{Achievements.FEATS[item.feat]}</font>`
			card.tick.Visible = isDone
		end
		done.Text = tostring(finished)
	end
	menu.toggle.Activated:Connect(function()
		menu.show()
		-- It opens on the first steps until the last one is done.
		if hasSteps then
			pick(STEPS)
		end
		refresh()
	end)
	Pad.onBack(menu.close, function()
		menu.hide()
		refresh()
	end)
	while true do
		refresh()
		task.wait(REFRESH_EVERY)
	end
end

return ContractScreen
