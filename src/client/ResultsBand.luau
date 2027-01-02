--!strict
-- The end of a match: a dark band across the arena with the result and the squad's place, the player's best stat big at
-- the left, their XP and Scrap at the right, and what to do next along the bottom. EVERYONE'S SCORES swaps the right
-- half for the table of fighters. From frames 04 and 05 in docs/screens/ten.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local HudText = require(Shared:WaitForChild("HudText"))
local Parts = require(Shared:WaitForChild("Parts"))
local Scoreboard = require(Shared:WaitForChild("Scoreboard"))
local UiText = require(Shared:WaitForChild("UiText"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local FightQueue = require(script.Parent:WaitForChild("FightQueue"))
local LevelBadge = require(script.Parent:WaitForChild("LevelBadge"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local Tablet = require(script.Parent:WaitForChild("Tablet"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
local UiImages = require(script.Parent:WaitForChild("UiImages"))
local UiSparks = require(script.Parent:WaitForChild("UiSparks"))

local ResultsBand = {}

export type Band = {
	frame: Frame,
	-- Call often. `results` is nothing outside the results, and `isCovered` while something else needs the screen.
	show: (
		results: HudText.Results?,
		state: HudText.State,
		screen: Vector2,
		isCovered: boolean,
		waits: boolean
	) -> (),
}

local pick = Ui.pick
local colors = Ui.colors
-- Below this many pixels of width, everything is stacked, as on an upright phone.
local NARROW = 600
-- The band's height, the most its content is wide, the room at its sides and ends, and between its three rows.
local HEIGHT, WIDEST = pick(586, 368), 1100
local SIDE, ENDS, GAP = pick(90, 26), pick(24, 10), pick(12, 4)
-- How far above the middle the band sits where there is room, and the least room above and below it.
local LIFT, EDGE = pick(22, 0), 2
-- The heights of the title's row and of the buttons' row, and the gap between the two halves.
local HEAD, FOOT, HALVES = pick(50, 30), pick(56, 40), pick(40, 18)
-- The right half, and the most of the content that it takes.
local GOT, GOT_SHARE = pick(430, 300), 0.5
-- The letters of the big number. A wide one gets smaller ones, about `DIGIT` of their height each.
local BIG, LEAST_BIG, DIGIT = pick(150, 86), 40, 0.56
-- Roblox draws no letters bigger than this, so a bigger number is drawn at this size and scaled up.
local MOST_TEXT = 100
-- The XP bar starts to fill when the burst behind the big number is mostly over.
local WELD_AT = 0.5
-- The buttons' widths: EVERYONE'S SCORES, BACK TO HANGAR and FIGHT AGAIN. Then the plate that says queued.
local SCORES_WIDE, BACK_WIDE, FIGHT_WIDE = pick(200, 137), pick(182, 124), pick(184, 125)
local QUEUED_WIDE, CANCEL_WIDE = pick(352, 258), pick(112, 78)
-- The room the line with the time needs beside the buttons.
local TIME_ROOM = pick(230, 180)
-- The table: how many fighters it lists at most, its rows, its letters and the columns.
local ROWS = 8
local HEADER_HEIGHT, ROW_HEIGHT = pick(29, 20), pick(30, 22)
local HEADER_TEXT, ROW_TEXT, CELL_SIDE = pick(14, 11), pick(15, 12), pick(12, 8)
local SCORE_WIDTH, DAMAGE_WIDTH = pick(80, 56), pick(90, 62)

type Line = { frame: Frame, cells: { TextLabel } }

local function clear(parent: Instance): Frame
	local frame = Instance.new("Frame")
	frame.BackgroundTransparency = 1
	frame.Parent = parent
	return frame
end

local function solid(parent: Instance, color: Color3): Frame
	local frame = Instance.new("Frame")
	frame.BackgroundColor3 = color
	frame.BorderSizePixel = 0
	frame.Parent = parent
	return frame
end

-- A line of text in the design's letters, `pc` pixels on a PC and `phone` on a phone. It never wraps.
local function words(parent: Instance, pc: number, phone: number, font: Font?, color: Color3?): TextLabel
	local label = Ui.label(parent, "", pc, font)
	label.TextSize = Ui.text(pc, phone)
	label.TextColor3 = color or colors.bone
	label.TextWrapped = false
	return label
end

-- As wide as its text, and `height` high.
local function fitted(label: TextLabel, height: number)
	label.AutomaticSize = Enum.AutomaticSize.X
	label.Size = UDim2.fromOffset(0, height)
end

local function place(item: GuiObject, x: number, y: number, width: number, height: number)
	item.Position, item.Size = UDim2.fromOffset(x, y), UDim2.fromOffset(width, height)
end

-- A bar with what the player had, and after it what the match added.
-- The last function fills the added part once, with a welding spark at its tip, after `wait` seconds.
local function gainBar(
	parent: Instance,
	color: Color3
): (Frame, (from: number, share: number) -> (), (wait: number) -> ())
	local well = solid(parent, colors.well)
	local had = solid(well, color)
	local added = solid(well, colors.warn)
	local start, gained, shown = 0, 0, 1
	local function draw(): number
		had.Size = UDim2.fromScale(start, 1)
		added.Position = UDim2.fromScale(start, 0)
		added.Size = UDim2.fromScale(gained * shown, 1)
		return start + gained * shown
	end
	return well,
		function(from: number, share: number)
			start = math.clamp(from, 0, 1)
			gained = math.clamp(share - from, 0, 1 - start)
			draw()
		end,
		function(wait: number)
			if gained > 0 then
				UiSparks.weld(well, wait, pick(40, 34), function(share)
					shown = share
					return draw()
				end)
			end
		end
end

-- "+1,240 Scrap" behind its picture.
local function gain(parent: Instance, icon: GuiObject, what: string): (Frame, TextLabel)
	local row = clear(parent)
	local list = Ui.list(row, pick(8, 5), true)
	list.VerticalAlignment = Enum.VerticalAlignment.Center
	icon.LayoutOrder = 1
	icon.Parent = row
	local amount = words(row, 24, 15, Ui.fonts.number)
	fitted(amount, pick(30, 20))
	amount.LayoutOrder = 2
	local name = words(row, 14, 11, nil, colors.dim)
	fitted(name, pick(30, 20))
	name.LayoutOrder = 3
	name.Text = what
	return row, amount
end

-- The picture of what the match gave, by its name in UiImages.
local function icon(name: string): ImageLabel
	local picture = Instance.new("ImageLabel")
	picture.BackgroundTransparency = 1
	picture.Size = UDim2.fromOffset(pick(28, 18), pick(28, 18))
	picture.Image = UiImages.icon(name) or ""
	return picture
end

local function line(parent: Instance): Line
	local holder = solid(parent, colors.plate)
	local cells: { TextLabel } = {}
	for at = 1, 3 do
		local cell = words(holder, 15, 12, if at == 1 then Ui.fonts.body else Ui.fonts.number)
		cell.TextTruncate = Enum.TextTruncate.AtEnd
		cells[at] = cell
	end
	return { frame = holder, cells = cells }
end

-- Puts a line's cells in their columns and gives it its place.
local function shape(made: Line, y: number, height: number, text: number)
	made.frame.Position, made.frame.Size = UDim2.fromOffset(0, y), UDim2.new(1, 0, 0, height)
	local name, second, third = made.cells[1], made.cells[2], made.cells[3]
	name.Position = UDim2.fromOffset(CELL_SIDE, 0)
	name.Size = UDim2.new(1, -2 * CELL_SIDE - SCORE_WIDTH - DAMAGE_WIDTH, 1, 0)
	second.Position, second.Size =
		UDim2.new(1, -CELL_SIDE - SCORE_WIDTH - DAMAGE_WIDTH, 0, 0), UDim2.new(0, SCORE_WIDTH, 1, 0)
	third.Position, third.Size = UDim2.new(1, -CELL_SIDE - DAMAGE_WIDTH, 0, 0), UDim2.new(0, DAMAGE_WIDTH, 1, 0)
	for _, cell in made.cells do
		cell.TextSize = Ui.text(text, text)
	end
end

function ResultsBand.create(parent: Instance): Band
	local player = Players.LocalPlayer
	local band = solid(parent, colors.steel)
	band.Name = "Results"
	band.BackgroundTransparency = 0.07
	band.Size = UDim2.fromScale(1, 0)
	-- Taps beside the buttons do nothing else.
	band.Active = true
	band.Visible = false
	for at = 0, 1 do
		local edge = solid(band, colors.line)
		edge.Position = UDim2.new(0, 0, at, -at)
		edge.Size = UDim2.new(1, 0, 0, 1)
	end
	local content = clear(band)

	local head = clear(content)
	local headList = Ui.list(head, pick(16, 10), true)
	headList.VerticalAlignment = Enum.VerticalAlignment.Bottom
	local title = words(head, 44, 26, Ui.fonts.title)
	fitted(title, HEAD)
	title.LayoutOrder = 1
	title.TextYAlignment = Enum.TextYAlignment.Bottom
	local under = words(head, 16, 12, nil, colors.dim)
	fitted(under, HEAD)
	under.LayoutOrder = 2
	under.TextYAlignment = Enum.TextYAlignment.Bottom
	local lift = Instance.new("UIPadding")
	lift.PaddingBottom = UDim.new(0, pick(6, 3))
	lift.Parent = under

	-- The left half: why, the big number, what it counts and three small numbers.
	local hero = clear(content)
	local bed = UiSparks.bed(hero)
	local note = words(hero, 17, 12, Ui.fonts.title, colors.ink)
	note.BackgroundTransparency = 0
	note.BackgroundColor3 = colors.on
	note.AutomaticSize = Enum.AutomaticSize.X
	local noteRoom = Instance.new("UIPadding")
	noteRoom.PaddingLeft, noteRoom.PaddingRight = UDim.new(0, pick(12, 8)), UDim.new(0, pick(12, 8))
	noteRoom.Parent = note
	local big = words(hero, BIG, BIG, Ui.fonts.title, colors.head)
	local grow = Instance.new("UIScale")
	grow.Parent = big
	local unit = words(hero, 32, 19, Ui.fonts.title)
	local small = clear(hero)
	Ui.list(small, pick(28, 16), true)
	local numbers: { { frame: Frame, value: TextLabel, label: TextLabel } } = {}
	for at = 1, 3 do
		local cell = clear(small)
		cell.LayoutOrder = at
		cell.Size = UDim2.fromScale(0, 1)
		Ui.hug(cell, Ui.list(cell, 0), Enum.AutomaticSize.X)
		local value = words(cell, 22, 14, Ui.fonts.number)
		fitted(value, pick(26, 17))
		local label = words(cell, 14, 11, nil, colors.dim)
		fitted(label, pick(17, 14))
		label.LayoutOrder = 1
		numbers[at] = { frame = cell, value = value, label = label }
	end

	-- The right half: the XP with the level and the next crate, and the Scrap with the part they work toward.
	local got = clear(content)
	local xpRow, xpAmount = gain(got, icon("Xp"), "XP")
	local levelPlate = Ui.panel(got)
	local badge = LevelBadge.create(levelPlate, pick(50, 34))
	local levelName = words(levelPlate, 15, 11, Ui.fonts.title)
	local levelText = words(levelPlate, 13, 11, Ui.fonts.number)
	levelText.TextXAlignment = Enum.TextXAlignment.Right
	local levelBar, fillLevel, weldLevel = gainBar(levelPlate, colors.meter)
	local levelLine = words(levelPlate, 13, 11, nil, colors.dim)
	-- A tenth level's news is long, so it gets smaller rather than cut.
	levelLine.TextScaled = true
	local levelFit = Instance.new("UITextSizeConstraint")
	levelFit.Parent = levelLine
	TvScale.limit(levelFit, Ui.text(13, 11))
	local crate = Ui.view(levelPlate)
	local scrapRow, scrapAmount = gain(got, icon("Scrap"), "Scrap")
	local goalPlate = Ui.panel(got)
	local stripe = solid(goalPlate, colors.scrap)
	local partView = Ui.view(goalPlate)
	local goalName = words(goalPlate, 16, 12, Ui.fonts.title)
	goalName.TextTruncate = Enum.TextTruncate.AtEnd
	local goalCount = words(goalPlate, 13, 11, Ui.fonts.number, colors.dim)
	goalCount.TextXAlignment = Enum.TextXAlignment.Right
	local goalBar, fillGoal = gainBar(goalPlate, colors.scrap)
	local goalWords = words(goalPlate, 13, 11, nil, colors.dim)
	goalWords.TextTruncate = Enum.TextTruncate.AtEnd
	local news = words(got, 13, 11, nil, colors.dim)
	news.TextTruncate = Enum.TextTruncate.AtEnd

	local scores = clear(content)
	local header = line(scores)
	for at, text in { "PLAYER", "SCORE", "DAMAGE" } do
		header.cells[at].Text = text
		header.cells[at].TextColor3 = colors.head
		header.cells[at].FontFace = Ui.fonts.title
	end
	local lines: { Line } = {}

	local foot = clear(content)
	local time = words(foot, 14, 11, nil, colors.dim)
	time.RichText = true
	time.TextWrapped = true
	local showScores = Ui.button(foot, "Everyone's scores")
	local back = Ui.button(foot, "Back to hangar")
	local fight = Ui.button(foot, "Fight again")
	Ui.tint(fight, "Main")
	for _, button in { showScores, back } do
		button.TextSize = Ui.text(17, 12)
	end
	fight.TextSize = Ui.text(24, 17)
	local queued = Ui.panel(foot)
	local waited = words(queued, 38, 26, Ui.fonts.number)
	local queueTitle = words(queued, 17, 13, Ui.fonts.title)
	local queueSub = words(queued, 14, 11, nil, colors.dim)
	local cancel = Ui.button(queued, "Cancel")
	cancel.TextSize = Ui.text(17, 12)

	-- What the player chose on these results. It starts over with the next ones.
	local isClosed, isScores = false, false
	local queuedAt: number? = nil
	local refusal: string? = nil
	local isAsking = false
	local last: HudText.Results? = nil
	local lastState: HudText.State? = nil
	-- The fighters of those results, and the player's squad. The server empties its scoreboard as the break starts.
	local lastBoard: { Scoreboard.Row } = {}
	local lastSquad: number? = nil
	local lastScreen, lastCovered, lastWaits = Vector2.zero, false, false
	-- Whether someone was reading the scores when the server's results ended.
	local isKept = false
	-- Whether the sparks for these results flew already. The band can close behind a window and come back.
	local hasSparked = false

	-- The band is see-through, and the name over the player's own head would stand right behind its title.
	local hidden: BillboardGui? = nil
	local function hideName(isHidden: boolean)
		if not isHidden then
			if hidden then
				hidden.Enabled = true
				hidden = nil
			end
			return
		end
		local character = player.Character
		local pilotHead = character and character:FindFirstChild("Head")
		local tag = pilotHead and pilotHead:FindFirstChild("PilotTag")
		if tag and tag:IsA("BillboardGui") and tag.Enabled then
			tag.Enabled, hidden = false, tag
		end
	end
	-- A phone's thumbstick and jump button would lie over the buttons. A seat may have turned them off already.
	local controlsWere: boolean? = nil
	local function hideControls(isHidden: boolean)
		if isHidden and controlsWere == nil then
			controlsWere = GuiService.TouchControlsEnabled
			GuiService.TouchControlsEnabled = false
		elseif not isHidden and controlsWere ~= nil then
			-- Only turned back on if the band turned them off: a pilot may have stood up from a seat meanwhile.
			if controlsWere then
				GuiService.TouchControlsEnabled = true
			end
			controlsWere = nil
		end
	end

	-- The table of fighters in a space `height` high.
	local function showTable(board: { Scoreboard.Row }, own: number?, height: number)
		local rows = Scoreboard.sorted(board)
		local most = math.clamp((height - HEADER_HEIGHT) // (ROW_HEIGHT + 2), 1, ROWS)
		shape(header, 0, HEADER_HEIGHT, HEADER_TEXT)
		-- Someone further down than the table is long takes its last row. Their place by score isn't the one in the title,
		-- which goes by who stood longest, so the table doesn't say it.
		for at = most + 1, #rows do
			if rows[at].id == player.UserId then
				rows[most] = rows[at]
				break
			end
		end
		for index = 1, math.max(#lines, math.min(#rows, most)) do
			local made = lines[index] or line(scores)
			lines[index] = made
			local fighter = if index <= most then rows[index] else nil
			made.frame.Visible = fighter ~= nil
			shape(made, HEADER_HEIGHT + 2 + (index - 1) * (ROW_HEIGHT + 2), ROW_HEIGHT, ROW_TEXT)
			if fighter then
				local isPlayer = fighter.id == player.UserId
				made.cells[1].Text = fighter.name
				made.cells[2].Text = UiText.number(fighter.score)
				made.cells[3].Text = UiText.number(fighter.dealt)
				made.frame.BackgroundColor3 = if isPlayer
					then colors.bone
					elseif fighter.squad == own then colors.mine
					else colors.others
				for _, cell in made.cells do
					cell.TextColor3 = if isPlayer then colors.ink else colors.bone
				end
			end
		end
	end

	-- Returns how high the left half is, `width` wide, with its pieces in place. The big number gets smaller where they
	-- would be higher than `most`, as on a small phone on its side.
	local function showHero(results: HudText.Results, width: number, most: number): number
		local y = 0
		note.Visible = results.note ~= nil
		if results.note then
			note.Text = string.upper(results.note)
			note.Position, note.Size = UDim2.fromOffset(0, y), UDim2.fromOffset(0, pick(31, 20))
			y += pick(31, 20)
		end
		local rest = y + pick(16, 8) + pick(36, 22) + if #results.small > 0 then pick(20, 9) + pick(43, 31) else 0
		local letters = math.min(
			BIG,
			width // (DIGIT * math.max(utf8.len(results.big) or 1, 1)),
			math.max((most - rest) / 1.05, LEAST_BIG)
		)
		local text = Ui.text(letters, letters)
		grow.Scale = math.max(text / MOST_TEXT, 1)
		big.TextSize = math.min(text, MOST_TEXT)
		big.Text = results.big
		place(big, 0, y, width / grow.Scale, letters * 1.05 / grow.Scale)
		y += math.ceil(letters * 1.05) + pick(16, 8)
		unit.Text = string.upper(results.unit)
		place(unit, 0, y, width, pick(36, 22))
		y += pick(36, 22)
		small.Visible = #results.small > 0
		for at, number in numbers do
			local shown = results.small[at]
			number.frame.Visible = shown ~= nil
			if shown then
				number.value.Text, number.label.Text = shown.value, shown.label
			end
		end
		if small.Visible then
			y += pick(20, 9)
			place(small, 0, y, width, pick(43, 31))
			y += pick(43, 31)
		end
		return y
	end

	-- The same for the right half.
	local function showGot(results: HudText.Results, width: number): number
		xpAmount.Text = `+{UiText.number(results.xp)}`
		place(xpRow, 0, 0, width, pick(30, 20))
		local y = pick(36, 23)
		local side, size = 6, pick(50, 34)
		place(levelPlate, 0, y, width, pick(82, 58))
		badge.show(results.level)
		place(badge.frame, side, pick(8, 4), size, size)
		local x = side + size + pick(16, 11)
		local crateSize = pick(46, 32)
		local room = width - x - crateSize - pick(18, 12)
		place(crate, width - crateSize - pick(10, 6), pick(10, 5), crateSize, crateSize)
		PartPreview.crate(crate, results.crate)
		levelName.Text = `LEVEL {results.level}`
		levelText.Text = results.levelText
		place(levelName, x, pick(18, 7), room, pick(18, 14))
		place(levelText, x, pick(18, 7), room, pick(18, 14))
		place(levelBar, x, pick(40, 24), room, pick(6, 5))
		fillLevel(results.levelFrom, results.levelShare)
		levelLine.Text = results.levelLine
		place(levelLine, x, pick(54, 35), width - x - 8, pick(18, 15))
		y += pick(82, 58) + pick(20, 8)

		scrapAmount.Text = `+{UiText.number(results.scrap)}`
		place(scrapRow, 0, y, width, pick(30, 20))
		y += pick(30, 20)
		local goal = results.goal
		goalPlate.Visible = goal ~= nil
		if goal then
			y += pick(6, 3)
			local height, picture = pick(70, 52), pick(74, 50)
			place(goalPlate, 0, y, width, height)
			local part = Parts.list[goal.id]
			stripe.BackgroundColor3 = Ui.gradeColor(part.grade)
			place(stripe, 0, 0, 4, height)
			place(partView, pick(10, 7), 2, picture, height - 4)
			PartPreview.part(partView, goal.id)
			local left = pick(10, 7) + picture + pick(10, 6)
			local across = width - left - pick(12, 8)
			local top = pick(9, 6)
			goalName.Text = string.upper(goal.name)
			-- A phone has no room for the price beside what they have.
			goalCount.Text = pick(1, 0) == 1 and `{goal.have} / {goal.price}` or goal.have
			place(goalName, left, top, across - pick(100, 54), pick(20, 15))
			place(goalCount, left, top, across, pick(20, 15))
			place(goalBar, left, top + pick(25, 18), across, pick(6, 5))
			fillGoal(goal.from, goal.share)
			goalWords.Text = goal.words
			place(goalWords, left, top + pick(35, 25), across, pick(18, 15))
			y += height
		end
		news.Visible = results.news ~= ""
		if news.Visible then
			news.Text = `New: {results.news}`
			y += pick(6, 2)
			place(news, 0, y, width, pick(18, 14))
			y += pick(18, 14)
		end
		return y
	end

	-- The row along the bottom. Returns how high it is.
	local function showFoot(results: HudText.Results, state: HudText.State, width: number, isNarrow: boolean): number
		local isQueued = player:GetAttribute("Queued") == true
		queuedAt = if isQueued then queuedAt or os.clock() else nil
		local again = HudText.again(
			isQueued,
			refusal or state.problem,
			if queuedAt then math.floor(os.clock() - queuedAt) else 0,
			state
		)
		local isFighter = not results.watched
		showScores.Visible, back.Visible = isFighter, isFighter
		showScores.Text = if isScores then "MY REWARDS" else "EVERYONE'S SCORES"
		-- Queued, it has a title. The clock is gone while the shared queue still looks.
		local isAgain = again.title ~= ""
		fight.Visible = isFighter and not isAgain
		queued.Visible = isFighter and isAgain
		local gap = pick(12, 8)
		local rightWide = if queued.Visible then math.min(QUEUED_WIDE, width) else FIGHT_WIDE
		-- While scores stay open into the break, nothing counts down.
		local seconds = UiText.colored(`<b>{state.timeLeft}</b>`, colors.bone:ToHex())
		local says = if state.phase ~= "End"
			then ""
			elseif isFighter then `Back in the hangar by itself in {seconds}`
			else `Closes in {seconds}`
		-- A "no" to going home shows also while they are queued.
		local problem = refusal or again.problem
		local isProblem = problem ~= nil and isFighter
		time.Text = if isProblem then problem or "" else says
		time.TextColor3 = if isProblem then colors.warn else colors.dim

		local height: number
		-- Also in a small window or on an upright tablet, where the plate that says queued leaves too little room beside it. It
		-- counts from the start, so the buttons stay where they are when the player queues.
		local isStacked = isNarrow or SCORES_WIDE + BACK_WIDE + QUEUED_WIDE + 2 * gap > width
		if isStacked and isFighter then
			local top = 34
			height = top + 40 + gap + 48
			place(time, 0, 0, width, 30)
			time.TextXAlignment = Enum.TextXAlignment.Center
			local half = (width - gap) / 2
			place(showScores, 0, top, half, 40)
			place(back, half + gap, top, half, 40)
			place(fight, 0, top + 40 + gap, width, 48)
			place(queued, 0, top + 40 + gap, width, 48)
		else
			height = FOOT
			local buttons = if isFighter then SCORES_WIDE + BACK_WIDE + rightWide + 2 * gap else 0
			local room = width - buttons - gap
			time.Visible = isProblem or room >= TIME_ROOM
			time.TextXAlignment = Enum.TextXAlignment.Left
			place(time, 0, 0, math.max(if isFighter then room else width, 0), FOOT)
			place(fight, width - rightWide, 0, rightWide, FOOT)
			place(queued, width - rightWide, 0, rightWide, FOOT)
			place(back, width - rightWide - gap - BACK_WIDE, 0, BACK_WIDE, FOOT)
			place(showScores, width - rightWide - 2 * gap - BACK_WIDE - SCORES_WIDE, 0, SCORES_WIDE, FOOT)
		end
		if isStacked then
			time.Visible = true
		end
		if queued.Visible then
			local high = queued.Size.Y.Offset
			local wide = queued.Size.X.Offset
			waited.Text = again.clock or ""
			queueTitle.Text = string.upper(again.title)
			queueSub.Text = again.sub
			waited.Visible = again.clock ~= nil
			local left = pick(16, 10) + if again.clock then pick(80, 54) else 0
			place(waited, pick(16, 10), 0, pick(80, 54), high)
			place(queueTitle, left, high / 2 - pick(21, 16), wide - left - CANCEL_WIDE, pick(21, 16))
			place(queueSub, left, high / 2, wide - left - CANCEL_WIDE, pick(19, 15))
			place(cancel, wide - CANCEL_WIDE, 0, CANCEL_WIDE, high)
		end
		return height
	end

	local function render()
		local results, state = last, lastState
		-- Everything else makes room for the results already while they wait for the plate that says who destroyed the mech.
		local isDue = results ~= nil and state ~= nil and not isClosed and not lastCovered
		band.Visible = isDue and not lastWaits
		player:SetAttribute("ResultsUp", if isDue then true else nil)
		hideName(isDue)
		hideControls(isDue)
		if not band.Visible or not results or not state then
			return
		end
		local screen = lastScreen
		local isNarrow = screen.X < NARROW
		local side = if isNarrow then 16 else math.max(math.min(SIDE, screen.X // 14), (screen.X - WIDEST) // 2)
		local width = screen.X - 2 * side
		local gap = if isNarrow then 12 else GAP
		local gotWidth = if isNarrow then width else math.min(GOT, math.floor(width * GOT_SHARE))
		local heroWidth = if isNarrow then width else width - gotWidth - HALVES
		title.Text = results.title
		title.TextColor3 = if results.won then colors.bone else colors.dim
		under.Text = results.line

		local footHeight = showFoot(results, state, width, isNarrow)
		-- Someone who only watched sees the scores and nothing of their own.
		local showsTable = results.watched or isScores
		hero.Visible = not results.watched and not (isNarrow and isScores)
		got.Visible = not showsTable
		scores.Visible = showsTable
		local around = 2 * ENDS + HEAD + footHeight + 2 * gap
		local highest = screen.Y - 2 * EDGE
		local heroHigh = if hero.Visible
			then showHero(results, heroWidth, if isNarrow then math.huge else highest - around)
			else 0
		local gotHigh = if got.Visible then showGot(results, gotWidth) else 0
		local tableHigh = HEADER_HEIGHT + ROWS * (ROW_HEIGHT + 2)
		-- Stacked, the band is as high as what is in it.
		local stacked = around + (if showsTable then tableHigh else heroHigh + gap + gotHigh)
		local height = math.min(if isNarrow then stacked else HEIGHT, highest)
		local body = height - around
		local top = math.max((screen.Y - height) / 2 - (if isNarrow then 0 else LIFT), 0)
		band.Position = UDim2.fromOffset(0, top)
		band.Size = UDim2.new(1, 0, 0, height)
		place(content, side, ENDS, width, height - 2 * ENDS)
		place(head, 0, 0, width, HEAD)
		place(foot, 0, height - 2 * ENDS - footHeight, width, footHeight)
		local bodyTop = HEAD + gap
		local function middle(high: number): number
			return bodyTop + math.max((body - high) // 2, 0)
		end
		if isNarrow then
			place(hero, 0, bodyTop, width, heroHigh)
			place(got, 0, bodyTop + heroHigh + gap, width, gotHigh)
			place(scores, 0, bodyTop, width, body)
		else
			place(hero, 0, middle(heroHigh), heroWidth, heroHigh)
			-- On a low screen it reaches up beside the title, so it never covers the buttons.
			place(got, width - gotWidth, middle(gotHigh) - math.max(gotHigh - body, 0), gotWidth, gotHigh)
			local high = math.min(tableHigh, body)
			local across = if results.watched then math.min(width, 2 * GOT) else gotWidth
			place(
				scores,
				if results.watched then (width - across) // 2 else width - gotWidth,
				middle(high),
				across,
				high
			)
		end
		if scores.Visible then
			showTable(lastBoard, lastSquad, scores.Size.Y.Offset)
		end
		if hero.Visible and got.Visible and not hasSparked then
			hasSparked = true
			-- Behind the digits themselves, which are lower than their line.
			local high = big.Size.Y.Offset * grow.Scale
			local wide = math.min(DIGIT * high / 1.05 * (utf8.len(results.big) or 1), heroWidth)
			local spot = { x = wide / 2, y = big.Position.Y.Offset + 0.53 * high, width = wide, height = 0.6 * high }
			UiSparks.burst(bed, spot, UiSparks.SPECIAL)
			weldLevel(WELD_AT)
		end
	end

	local function ask(join: boolean | "home", done: (() -> ())?)
		if isAsking then
			return
		end
		isAsking, refusal = true, nil
		task.spawn(function()
			local worked, why = FightQueue.ask(join)
			isAsking = false
			refusal = if worked then nil else why
			if worked and done then
				done()
			end
			render()
		end)
	end
	local function close()
		isClosed = true
		render()
	end
	-- BACK TO HANGAR. On a match's server it moves them too, and the results stay if the server says no.
	local function leave()
		if FightQueue.isMatchServer() and not (last and last.watched) then
			ask("home", close)
		else
			close()
		end
	end
	-- B leaves the scores first, and the results after that.
	local function stepBack()
		if isScores then
			isScores = false
			render()
		else
			leave()
		end
	end
	fight.Activated:Connect(function()
		ask(true)
	end)
	cancel.Activated:Connect(function()
		ask(false)
	end)
	showScores.Activated:Connect(function()
		isScores = not isScores
		render()
	end)
	Pad.onBack(back, leave)
	Pad.panel(
		band,
		-- A window of the hangar or the tablet lies over the band, and a controller stays in there.
		function()
			return not HangarMenu.isOpen() and not Tablet.isOpen()
		end,
		stepBack,
		function()
			return if fight.Visible then fight elseif queued.Visible then cancel else nil
		end
	)

	return {
		frame = band,
		show = function(
			results: HudText.Results?,
			state: HudText.State,
			screen: Vector2,
			isCovered: boolean,
			waits: boolean
		)
			-- With the scores being read, the band stays open after the server's results end, until it is closed or the
			-- next match starts. Going back from the scores to the rewards isn't closing it.
			isKept = not results and (isScores or isKept) and not isClosed and state.phase == "Break"
			if results then
				last = results
				if state.board and #state.board > 0 then
					lastBoard, lastSquad = state.board, state.squad
				end
			elseif not isKept then
				last, refusal, queuedAt = nil, nil, nil
				lastBoard, lastSquad = {}, nil
				isClosed, isScores = false, false
				hasSparked = false
			end
			lastState, lastScreen, lastCovered, lastWaits = state, screen, isCovered, waits
			render()
		end,
	}
end

return ResultsBand
