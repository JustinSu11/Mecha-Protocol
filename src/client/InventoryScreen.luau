--!strict
-- The parts window: every part the player owns as a grid of cards, with its kinds at the left and the picked part at
-- the right, as in Robocraft's inventory. A second tab fuses ten spare parts of one grade into one of the next, and
-- a third switches between saved mechs.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Fusing = require(Shared:WaitForChild("Fusing"))
local Grades = require(Shared:WaitForChild("Grades"))
local Inventory = require(Shared:WaitForChild("Inventory"))
local InventoryLayout = require(Shared:WaitForChild("InventoryLayout"))
local PartInfo = require(Shared:WaitForChild("PartInfo"))
local PadPick = require(Shared:WaitForChild("PadPick"))
local PartPrices = require(Shared:WaitForChild("PartPrices"))
local Parts = require(Shared:WaitForChild("Parts"))
local UiText = require(Shared:WaitForChild("UiText"))
local StatBars = require(Shared:WaitForChild("StatBars"))
local TextPx = require(Shared:WaitForChild("TextPx"))
local CardFill = require(script.Parent:WaitForChild("CardFill"))
local CardPictures = require(script.Parent:WaitForChild("CardPictures"))
local FilterBar = require(script.Parent:WaitForChild("FilterBar"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local KindColumn = require(script.Parent:WaitForChild("KindColumn"))
local MechList = require(script.Parent:WaitForChild("MechList"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local PartCard = require(script.Parent:WaitForChild("PartCard"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local PressTwice = require(script.Parent:WaitForChild("PressTwice"))
local TitlesScreen = require(script.Parent:WaitForChild("TitlesScreen"))
local TopStrip = require(script.Parent:WaitForChild("TopStrip"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local InventoryScreen = {}

local REFRESH_EVERY = 0.2
local STEP_WIDTH = 48
-- Where the parts to make come in the fusing page, after every part that can go in.
local TARGETS = 1000
local TABS = { "Parts", "Fuse", "Mechs" }
-- The two pictures on the fusing page, in pixels, and how wide that page gets.
local FUSE_ART, FUSE_WIDTH = 96, 520
-- The picked part's picture is never lower than this, in pixels.
local ART_LEAST = 36
-- How wide the scroll bar of its list is.
local LIST_BAR = 6
-- The picked part's panel, on a big screen and on a phone, as in the builder: the strip with its grade, its picture, its
-- name, a number's line, its name's and value's width and its bar, the text, the buttons, the room inside and between.
type Fit = {
	strip: number,
	art: number,
	name: number,
	text: number,
	stat: number,
	label: number,
	value: number,
	bar: number,
	button: number,
	inset: number,
	gap: number,
}
local BIG: Fit = {
	strip = 20,
	art = 150,
	name = 24,
	text = 13,
	stat = 20,
	label = 80,
	value = 52,
	bar = 8,
	button = 34,
	inset = 10,
	gap = 6,
}
local SMALL: Fit = {
	strip = 17,
	art = 72,
	name = 15,
	text = 11,
	stat = 17,
	label = 54,
	value = 40,
	bar = 6,
	button = 34,
	inset = 6,
	gap = 3,
}
-- The color of a part's number, where it has its own, as in the builder. The rest are white.
local STAT_COLORS: { [string]: Color3 } = { Damage = Ui.colors.bad, Range = Ui.colors.shield }
-- The letters of the window's name in the heading, and of TITLES beside the close button.
local NAME_TEXT, PHONE_NAME_TEXT, TITLES_TEXT, PHONE_TITLES_TEXT = 24, 16, 15, 12
-- Room in the heading for the number of parts, the close button and the TITLES button, and what is between two things.
local COUNT_WIDTH, CLOSE_WIDTH, TITLES_WIDTH, HEAD_GAP = Ui.pick(80, 64), 44, Ui.pick(84, 68), 8
-- The least room at each end of the heading, as in the shop's.
local HEAD_SIDE = Ui.pick(16, 8)

function InventoryScreen.start()
	local askSpares = assert(ReplicatedStorage:WaitForChild("SpareParts", math.huge))
	local askFuse = assert(ReplicatedStorage:WaitForChild("FuseParts", math.huge))
	local trade = assert(ReplicatedStorage:WaitForChild("TradePart", math.huge))
	if not askSpares:IsA("RemoteFunction") or not askFuse:IsA("RemoteFunction") or not trade:IsA("RemoteFunction") then
		return
	end
	-- It fills the screen like the shop, over the hangar.
	local menu = HangarMenu.create("Inventory", -3, true, true)
	local header, body = menu.window.header, menu.window.body
	menu.panel.Visible = false
	menu.window.title.Text = "Your parts"
	local tabButtons = Ui.tabs(header, TABS)
	local tabRow = header:FindFirstChild("Tabs")
	-- Titles are something the player has too, so their window opens from here.
	local titles = Ui.button(header, "Titles")
	titles.AnchorPoint = Vector2.new(1, 0.5)
	titles.Size = UDim2.fromOffset(TITLES_WIDTH, Ui.tall(34))
	titles.TextSize = Ui.text(TITLES_TEXT, PHONE_TITLES_TEXT)
	local partCount = Ui.label(header, "", 14, Ui.fonts.number)
	partCount.AnchorPoint = Vector2.new(1, 0)
	partCount.Size = UDim2.new(0, COUNT_WIDTH, 1, -2)
	partCount.TextXAlignment = Enum.TextXAlignment.Right
	partCount.TextWrapped = false
	-- The heading lies in the strip at the top, clear of Roblox's own buttons. Where the tabs don't fit beside the rest,
	-- as on an upright phone, they get a line of their own below it, as in the shop.
	local function layHeader(width: number)
		local taken, takenRight = TopStrip.taken(header)
		local left, right = math.max(taken, HEAD_SIDE), math.max(takenRight, HEAD_SIDE)
		local titlesAt = right + CLOSE_WIDTH + HEAD_GAP
		titles.Position = UDim2.new(1, -titlesAt, 0.5, -1)
		local countAt = titlesAt + TITLES_WIDTH + HEAD_GAP
		partCount.Position = UDim2.new(1, -countAt, 0, 0)
		local name = TextPx.capitals("YOUR PARTS", Ui.pick(NAME_TEXT, PHONE_NAME_TEXT)) + HEAD_GAP
		local tabs = Ui.wholeTabs(TABS)
		local hasCount = width - left - countAt >= name + tabs + COUNT_WIDTH
		local beside = width - left - if hasCount then countAt + COUNT_WIDTH else titlesAt + TITLES_WIDTH
		local isBelow = beside - HEAD_GAP < Ui.leastTabs(TABS)
		local isNamed = if isBelow then width - left - titlesAt - TITLES_WIDTH >= name else beside >= name + tabs
		partCount.Visible = hasCount
		menu.window.title.Visible = isNamed
		menu.window.title.Position = UDim2.fromOffset(left, 0)
		menu.window.title.Size = UDim2.new(0, name, 1, -2)
		local start = left + if isNamed then name else 0
		local top = Ui.HEADER_HEIGHT + if isBelow then Ui.TABS_HEIGHT else 0
		body.Position = UDim2.fromOffset(0, top)
		body.Size = UDim2.new(1, 0, 1, -top)
		if tabRow and tabRow:IsA("ScrollingFrame") then
			local room = if isBelow then width - 2 * HEAD_SIDE else left + beside - start - HEAD_GAP
			tabRow.Position = if isBelow
				then UDim2.fromOffset(HEAD_SIDE, Ui.HEADER_HEIGHT)
				else UDim2.fromOffset(start, 0)
			tabRow.Size = UDim2.fromOffset(room, if isBelow then Ui.TABS_HEIGHT else Ui.HEADER_HEIGHT - 2)
			Ui.fitTabs(tabButtons, room)
		end
	end
	local list = Instance.new("Frame")
	list.Size = UDim2.fromScale(1, 1)
	-- The hangar steps back behind the cards, so they are what stands out.
	list.BackgroundColor3 = Ui.colors.well
	list.BackgroundTransparency = Ui.BACK_FADE
	list.BorderSizePixel = 0
	list.Parent = body
	-- Taps between its buttons must not fire the mech's weapons.
	list.Active = true
	local panel = Ui.scroll(body, 6, 12)
	panel.Active = true
	panel.AnchorPoint = Vector2.new(0.5, 0)
	panel.Position = UDim2.new(0.5, 0, 0, 10)
	panel.Size = UDim2.new(1, -20, 1, -20)
	panel.BackgroundColor3 = Ui.colors.steel
	panel.BackgroundTransparency = Ui.PANEL_FADE
	local panelLimit = Instance.new("UISizeConstraint")
	panelLimit.MaxSize = Vector2.new(FUSE_WIDTH, math.huge)
	panelLimit.Parent = panel

	-- The highest grade has nothing above it to become.
	local fusable = #Grades.names - 1
	-- The fusing page has a row for each part of a grade, so the grade with the most parts needs the most rows.
	local mostRows = 0
	for at = 1, #Grades.names do
		mostRows = math.max(mostRows, #Parts.ofGrade(at))
	end

	local tab = "Parts"
	local mechs = MechList.new(body, function()
		return menu.isShown() and tab == "Mechs"
	end)
	mechs.frame.Visible = false
	local owned: { [string]: number } = {}
	local spares: { [string]: number } = {}
	local message = ""
	-- Whether the parts could not be loaded.
	local loadFailed = false

	-- The kinds, the cards, and the picked part.
	local kind: Parts.Kind? = nil
	local picked: string? = nil
	local pickKind: (Parts.Kind?) -> ()
	local kinds = KindColumn.create(list, function(wanted: Parts.Kind?)
		pickKind(wanted)
	end)
	local refreshList: () -> ()
	local filters = FilterBar.create(list, function()
		refreshList()
	end)
	local shelf = Instance.new("ScrollingFrame")
	shelf.Selectable = false
	shelf.BackgroundTransparency = 1
	shelf.BorderSizePixel = 0
	shelf.CanvasSize = UDim2.new()
	shelf.ScrollingDirection = Enum.ScrollingDirection.Y
	shelf.ScrollBarThickness = 6
	shelf.ScrollBarImageColor3 = Ui.colors.dim
	-- The white line around a picked card at the edge isn't cut off.
	Ui.pad(shelf, 2)
	local grid = Instance.new("UIGridLayout")
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = shelf
	grid:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(function()
		shelf.CanvasSize = UDim2.fromOffset(0, grid.AbsoluteContentSize.Y / TvScale.now() + 4)
	end)
	shelf.Parent = list
	local cards: { [string]: PartCard.Card } = {}
	-- What the grid says while it has no cards.
	local empty = Ui.label(list, "", 14, Ui.fonts.strong)
	empty.BackgroundColor3 = Ui.colors.steel
	empty.BackgroundTransparency = Ui.PANEL_FADE
	empty.TextXAlignment = Enum.TextXAlignment.Center

	local side = Ui.panel(list)
	side.Active = true
	side.ClipsDescendants = true
	local strip = Ui.label(side, "", 15, Ui.fonts.title)
	strip.BackgroundTransparency = 0
	strip.TextColor3 = Ui.colors.ink
	strip.TextWrapped = false
	strip.TextTruncate = Enum.TextTruncate.AtEnd
	Ui.pad(strip, 7, 0)
	local about = Ui.scroll(side, 4)
	local aboutPad = Instance.new("UIPadding")
	aboutPad.Parent = about
	-- The bar's room stays free without a bar. Otherwise a text wraps when the bar shows and unwraps when it leaves, and
	-- the panel's height never settles.
	about.ScrollBarThickness = LIST_BAR
	about.VerticalScrollBarInset = Enum.ScrollBarInset.Always
	local stage = Instance.new("Frame")
	stage.LayoutOrder = 1
	stage.BorderSizePixel = 0
	stage.Parent = about
	local stageView = Ui.view(stage)
	stageView.Size = UDim2.fromScale(1, 1)
	stageView.ZIndex = 3
	local partName = Ui.label(about, "", BIG.name, Ui.fonts.title)
	partName.LayoutOrder = 2
	partName.TextWrapped = false
	partName.TextTruncate = Enum.TextTruncate.AtEnd
	local stats: { Ui.Stat } = {}
	for at = 1, StatBars.MOST do
		local stat = Ui.stat(about, 2 + at)
		stat.name.FontFace = Ui.fonts.title
		-- The track has no line around it.
		local edge = stat.bar.frame:FindFirstChildOfClass("UIStroke")
		if edge then
			edge.Enabled = false
		end
		stats[at] = stat
	end
	local actions = Instance.new("Frame")
	actions.BackgroundTransparency = 1
	actions.LayoutOrder = 20
	actions.Parent = about
	local fuseThese = Ui.button(actions, "FUSE")
	Ui.tint(fuseThese, "Main")
	local sellOne = Ui.button(actions, "")
	local selling = PressTwice.create()
	-- The long list of facts waits behind a button.
	local showsAll = false
	local moreInfo = Ui.button(side, "")
	moreInfo.AnchorPoint = Vector2.new(0.5, 1)
	local detail = Ui.label(about, "", BIG.text)
	detail.LayoutOrder = 21
	detail.Size = UDim2.new(1, 0, 0, 20)
	detail.RichText = true
	detail.TextColor3 = Ui.colors.dim
	detail.TextYAlignment = Enum.TextYAlignment.Top
	Ui.fitText(detail)

	-- The fusing page.
	local grade = 1
	local used: { [string]: number } = {}
	local total = 0
	local target: string? = nil
	local busy = false
	-- The parts going in, an arrow, and the part that comes out.
	local fuseRow = Instance.new("Frame")
	fuseRow.Size = UDim2.new(1, 0, 0, FUSE_ART)
	fuseRow.BackgroundTransparency = 1
	fuseRow.LayoutOrder = 1
	fuseRow.Parent = panel
	local rowLayout = Instance.new("UIListLayout")
	rowLayout.FillDirection = Enum.FillDirection.Horizontal
	rowLayout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	rowLayout.VerticalAlignment = Enum.VerticalAlignment.Center
	rowLayout.Padding = UDim.new(0, 12)
	rowLayout.SortOrder = Enum.SortOrder.LayoutOrder
	rowLayout.Parent = fuseRow
	local function fuseArt(order: number): (Frame, ViewportFrame, TextLabel)
		local art = Instance.new("Frame")
		art.Size = UDim2.fromOffset(FUSE_ART, FUSE_ART)
		art.LayoutOrder = order
		art.BorderSizePixel = 0
		Ui.corner(art, 2)
		Ui.stroke(art)
		art.ClipsDescendants = true
		art.Parent = fuseRow
		local view = Ui.view(art)
		view.Size = UDim2.fromScale(1, 1)
		view.ZIndex = 3
		-- A count or a "?" over the picture, for when there is no part to show yet.
		local mark = Ui.label(art, "", 28, Ui.fonts.title)
		mark.Size = UDim2.fromScale(1, 1)
		mark.TextXAlignment = Enum.TextXAlignment.Center
		mark.ZIndex = 4
		Ui.outline(mark)
		return art, view, mark
	end
	local fromArt, fromView, fromMark = fuseArt(1)
	local arrow = Ui.label(fuseRow, "→", 44, Ui.fonts.title)
	arrow.LayoutOrder = 2
	arrow.Size = UDim2.fromOffset(48, FUSE_ART)
	arrow.TextColor3 = Ui.colors.head
	arrow.TextXAlignment = Enum.TextXAlignment.Center
	local toArt, toView, toMark = fuseArt(3)
	local info = Ui.card(panel, 2)
	local progress = Ui.bar(panel, Ui.colors.meter)
	progress.frame.Size = UDim2.new(1, 0, 0, 8)
	progress.frame.LayoutOrder = 3
	local fuseButton = Ui.button(panel, "", 4)
	fuseButton.Size = UDim2.new(1, 0, 0, Ui.tall(38))
	Ui.tint(fuseButton, "Main")
	local clearButton = Ui.button(panel, "TAKE THEM ALL OUT", 5)
	-- The grade, with a button on each side to step through them.
	local gradeRow = Instance.new("Frame")
	gradeRow.Size = UDim2.new(1, 0, 0, Ui.tall(34))
	gradeRow.BackgroundTransparency = 1
	gradeRow.LayoutOrder = 6
	gradeRow.Parent = panel
	local gradeDown = Ui.button(gradeRow, "<")
	gradeDown.Size = UDim2.new(0, STEP_WIDTH, 1, 0)
	local gradeUp = Ui.button(gradeRow, ">")
	gradeUp.AnchorPoint = Vector2.new(1, 0)
	gradeUp.Position = UDim2.fromScale(1, 0)
	gradeUp.Size = UDim2.new(0, STEP_WIDTH, 1, 0)
	local gradeName = Ui.label(gradeRow, "", 16, Ui.fonts.title)
	gradeName.Position = UDim2.fromOffset(STEP_WIDTH, 0)
	gradeName.Size = UDim2.new(1, -2 * STEP_WIDTH, 1, 0)
	gradeName.TextXAlignment = Enum.TextXAlignment.Center
	local fillButton = Ui.button(panel, "ADD ALL EXTRA COPIES", 7)
	local sourceTitle = Ui.section(panel, "Your spare parts", 9)
	local targetTitle = Ui.section(panel, "Pick the part to make", TARGETS)
	local sources: { Ui.Row } = {}
	local targets: { Ui.Row } = {}
	-- The parts that can go in, and the ones that can come out.
	local froms, tos = Parts.ofGrade(1), Parts.ofGrade(2)
	local function setGrade(to: number)
		grade = to
		froms, tos = Parts.ofGrade(to), Parts.ofGrade(to + 1)
	end

	local function clear()
		table.clear(used)
		total = 0
		target = nil
	end

	-- How many copies the player can lose and still have one.
	local function extra(id: string): number
		return Fusing.extra(owned[id] or 0, spares[id] or 0)
	end

	local function refreshFuse()
		local full = total == Fusing.COUNT
		local from, to = Grades.shown[grade], Grades.shown[grade + 1]
		local fromColor, toColor = Ui.gradeColor(grade), Ui.gradeColor(grade + 1)
		PartCard.paint(fromArt, fromColor)
		PartCard.paint(toArt, toColor)
		-- The first part added stands for the rest, under how many of the ten are in.
		local first: string? = nil
		for id, count in used do
			if count > 0 and (not first or id < first) then
				first = id
			end
		end
		if first and menu.isShown() then
			PartPreview.part(fromView, first)
		end
		fromView.Visible = first ~= nil
		fromMark.Text = `{total}/{Fusing.COUNT}`
		local made = target
		if made and menu.isShown() then
			PartPreview.part(toView, made)
		end
		toView.Visible = made ~= nil
		toMark.Text = if made then "" else "?"
		local available, extraLeft = 0, false
		for _, id in froms do
			available += spares[id] or 0
			extraLeft = extraLeft or extra(id) > (used[id] or 0)
		end
		info.Text = `{message}<b>{total} of {Fusing.COUNT}</b> {UiText.colored(`{from}-Grade`, fromColor:ToHex())} parts `
			.. `added.\n`
			.. (
				if full
					then `Pick the {UiText.colored(`{to}-Grade`, toColor:ToHex())} part to make.`
					elseif available == 0 then "Try another grade with the arrows below."
					else "Parts on your saved builds aren't listed."
			)
		progress.set(total / Fusing.COUNT)
		local pick = target
		fuseButton.Visible = full and pick ~= nil
		if pick then
			fuseButton.Text = `FUSE {Fusing.COUNT} PARTS INTO 1 {string.upper(Parts.list[pick].name)}`
		end
		clearButton.Visible = total > 0
		gradeRow.Visible = total == 0
		gradeName.Text = string.upper(`{from}-Grade`)
		gradeName.TextColor3 = fromColor
		for at, row in sources do
			local id = froms[at]
			local have = if id then spares[id] or 0 else 0
			row.button.Visible = not full and have > 0
			if not id then
				continue
			end
			row.stripe.BackgroundColor3 = fromColor
			local added = used[id] or 0
			-- With a copy on a saved mech, the spare ones run out before the last one.
			local canAdd = added < have
			local last = if canAdd and (owned[id] or 0) - added == 1 then ", next is your last one" else ""
			Ui.fillRow(row, Parts.list[id].name, `{added} of {have} added{last}`, if canAdd then "+1" else "")
		end
		sourceTitle.Visible = not full
		sourceTitle.Text = if available > 0 then "YOUR SPARE PARTS" else string.upper(`No spare {from}-Grade parts`)
		-- It never takes the last copy of a part. Those go in one by one.
		fillButton.Visible = not full and extraLeft
		targetTitle.Visible = full
		for at, row in targets do
			local id = tos[at]
			row.button.Visible = full and id ~= nil
			if not id then
				continue
			end
			row.stripe.BackgroundColor3 = toColor
			row.title.TextColor3 = toColor
			Ui.fillRow(row, Parts.list[id].name, `{to}-Grade {string.lower(Parts.list[id].kind)}`, "")
			Ui.pickRow(row, id == pick)
		end
	end

	-- Whether fusing could use the picked part: it has a spare copy and a grade above it.
	local function canFuse(id: string): boolean
		return (spares[id] or 0) > 0 and Parts.list[id].grade <= fusable
	end

	local aboutRows = about:FindFirstChildOfClass("UIListLayout")
	-- FUSE, SELL and MORE INFO: MORE INFO has a line of its own at the bottom of the panel. Where that is too much for a
	-- low screen, it moves up beside the others and SELL, which has the longest text, gets the most room.
	local isOneLine = false
	local function layButtons(fit: Fit)
		local fuses, sells = fuseThese.Visible, sellOne.Visible
		local tall = Ui.tall(fit.button)
		if isOneLine then
			local count = if fuses and sells then 3 else 2
			local most = if count == 3 then 0.46 else 0.5
			local less = if count == 3 then (1 - most) / 2 else 0.5
			moreInfo.Parent, moreInfo.AnchorPoint = actions, Vector2.new(1, 0)
			moreInfo.Position, moreInfo.Size = UDim2.fromScale(1, 0), UDim2.new(less, -3, 1, -4)
			fuseThese.Size = UDim2.new(less, -3, 1, -4)
			sellOne.Position = if fuses then UDim2.new(less, 1, 0, 0) else UDim2.new()
			sellOne.Size = UDim2.new(most, if fuses then -2 else -3, 1, -4)
		else
			moreInfo.Parent, moreInfo.AnchorPoint = side, Vector2.new(0.5, 1)
			moreInfo.Position = UDim2.new(0.5, 0, 1, -fit.inset)
			moreInfo.Size = UDim2.new(1, -2 * fit.inset, 0, tall)
			-- Side by side, or the whole line for the only one.
			fuseThese.Size = if sells then UDim2.new(0.5, -3, 1, -4) else UDim2.new(1, 0, 1, -4)
			sellOne.Position = if fuses then UDim2.new(0.5, 3, 0, 0) else UDim2.new()
			sellOne.Size = if fuses then UDim2.new(0.5, -3, 1, -4) else UDim2.new(1, 0, 1, -4)
		end
		moreInfo.Text = if isOneLine
			then (if showsAll then "Less" else "Info")
			else (if showsAll then "Less info" else "More info")
		about.Size = UDim2.new(1, 0, 1, -fit.strip - if isOneLine then 0 else fit.inset + tall)
	end
	-- Puts the pieces where the design has them for this screen.
	local latest: InventoryLayout.Layout? = nil
	local function fitAbout()
		local layout = latest
		local room, lines = layout and layout.detail, aboutRows
		if not layout or not room or not lines then
			return
		end
		-- The panel is as tall as what is in it, up to the room it has.
		local fit = if layout.small then SMALL else BIG
		local rows = lines.AbsoluteContentSize.Y / TvScale.now()
		if stage.Visible then
			rows -= stage.AbsoluteSize.Y / TvScale.now() + fit.gap
		end
		local button = Ui.tall(fit.button) + fit.inset
		local tall = fit.strip + fit.inset + rows + button
		-- The long list never fits, so it leaves the buttons where they were.
		isOneLine = actions.Visible and (if showsAll then isOneLine else tall > room.h)
		if isOneLine then
			tall -= button
		end
		layButtons(fit)
		-- Where the rest doesn't fit beside the picture, the picture gets lower or leaves. The card in the list has it too.
		local art = math.min(fit.art, room.h - tall - fit.gap)
		stage.Visible = art >= ART_LEAST
		stage.Size = UDim2.new(1, 0, 0, math.max(art, ART_LEAST))
		if stage.Visible then
			tall += art + fit.gap
		end
		side.Size = UDim2.fromOffset(room.w, math.min(tall, room.h))
	end
	local function arrange()
		layHeader(TvScale.size(menu.window.frame).X)
		local size = TvScale.size(body)
		if size.X <= 0 or size.Y <= 0 then
			return
		end
		local layout = InventoryLayout.of(size.X, size.Y, picked ~= nil)
		latest = layout
		local fit = if layout.small then SMALL else BIG
		kinds.frame.Position = UDim2.fromOffset(layout.kinds.x, layout.kinds.y)
		kinds.frame.Size = UDim2.fromOffset(layout.kinds.w, layout.kinds.h)
		kinds.resize(layout.small)
		filters.place(layout.filters, layout.cards, layout.small)
		shelf.Position = UDim2.fromOffset(layout.cards.x - 2, layout.cards.y - 2)
		shelf.Size = UDim2.fromOffset(layout.cards.w + 4, layout.cards.h + 4)
		empty.Position = UDim2.fromOffset(layout.cards.x, layout.cards.y)
		empty.Size = UDim2.fromOffset(layout.cards.w, 56)
		grid.CellSize = TvScale.cell(layout.card.w, layout.card.h)
		grid.CellPadding = UDim2.fromOffset(layout.gap, layout.gap)
		for _, card in cards do
			card.resize(layout.small)
		end
		local room = layout.detail
		if room then
			side.Position = UDim2.fromOffset(room.x, room.y)
		end
		local phone = if layout.small then fit.text else nil
		strip.Size = UDim2.new(1, 0, 0, fit.strip)
		strip.TextSize = Ui.text(fit.text, phone)
		about.Position = UDim2.fromOffset(0, fit.strip)
		aboutPad.PaddingLeft = UDim.new(0, fit.inset)
		aboutPad.PaddingRight = UDim.new(0, fit.inset - LIST_BAR)
		aboutPad.PaddingBottom = UDim.new(0, fit.inset)
		if aboutRows then
			aboutRows.Padding = UDim.new(0, fit.gap)
		end
		partName.TextSize = Ui.text(fit.name, if layout.small then fit.name else nil)
		partName.Size = UDim2.new(1, 0, 0, partName.TextSize)
		for _, stat in stats do
			stat.frame.Size = UDim2.new(1, 0, 0, fit.stat)
			stat.name.Size = UDim2.new(0, fit.label, 1, 0)
			stat.name.TextSize = Ui.text(fit.text, phone)
			stat.bar.frame.Position = UDim2.new(0, fit.label + 8, 0.5, 0)
			stat.bar.frame.Size = UDim2.new(1, -fit.label - fit.value - 16, 0, fit.bar)
			stat.value.Size = UDim2.new(0, fit.value, 1, 0)
			stat.value.TextSize = Ui.text(fit.text, phone)
		end
		actions.Size = UDim2.new(1, 0, 0, Ui.tall(fit.button) + 4)
		detail.TextSize = Ui.text(fit.text, phone)
		moreInfo.TextSize = Ui.text(fit.text, phone)
		fitAbout()
	end
	body:GetPropertyChangedSignal("AbsoluteSize"):Connect(arrange)
	-- After the menu's own follower, so this one has the last word about the heading.
	TopStrip.follow(menu.window.frame, function()
		layHeader(TvScale.size(menu.window.frame).X)
	end)
	if aboutRows then
		aboutRows:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(fitAbout)
	end

	local function refreshAbout(id: string)
		local part = Parts.list[id]
		local color = Ui.gradeColor(part.grade)
		strip.BackgroundColor3 = color
		-- "SpiderLeg" reads as two words.
		local job = string.gsub(Parts.jobs[id], "(%l)(%u)", "%1 %2")
		strip.Text = string.upper(`{Grades.shown[part.grade]} · {job}`)
		PartCard.paint(stage, color)
		if menu.isShown() then
			PartPreview.part(stageView, id)
		end
		partName.Text = string.upper(part.name)
		local bars = StatBars.of(id)
		for at, stat in stats do
			local bar = bars[at]
			stat.frame.Visible = bar ~= nil
			if bar then
				stat.name.Text = string.upper(bar.name)
				stat.value.Text = PartInfo.number(bar.value)
				stat.bar.set(bar.share, STAT_COLORS[bar.name] or Ui.colors.meter)
			end
		end
		local have, more = owned[id] or 0, extra(id)
		local lines = if showsAll then PartInfo.lines(id) else { Ui.brief(id) }
		local price = PartPrices.sell(id)
		if price and showsAll then
			table.insert(lines, `A spare one sells for {UiText.number(price)} Scrap`)
		end
		local count = `{message}<b>You own {have}</b>, {more} spare`
		detail.Text = `{count}\n` .. table.concat(lines, "\n")
		local fuses, sells = canFuse(id), more > 0 and price ~= nil
		fuseThese.Visible, sellOne.Visible, actions.Visible = fuses, sells, fuses or sells
		local fit = if latest and latest.small then SMALL else BIG
		local letters = Ui.text(fit.text + 2, if fit == SMALL then fit.text + 2 else nil)
		fuseThese.TextSize, sellOne.TextSize = letters, letters
		sellOne.Text = if selling.isAsked(id) then "PRESS AGAIN" else `SELL · {UiText.number(price or 0)}`
		fitAbout()
	end

	local function countParts(): number
		local count = 0
		for id, have in owned do
			if Parts.list[id] then
				count += have
			end
		end
		return count
	end

	local drawPictures = CardPictures.create(shelf, function(id)
		cards[id].draw()
	end, function(id)
		return cards[id].isWaiting()
	end, function()
		-- A hidden page doesn't build its 3D windows.
		if not latest or tab ~= "Parts" or not menu.isShown() then
			return nil, nil
		end
		return latest.columns, latest.card.h + latest.gap
	end)

	-- The parts in the list, in its order.
	local ids: { string } = {}
	-- Returns whether the card had to be made.
	local function showCard(id: string, at: number): boolean
		local old = cards[id]
		local card = old or PartCard.create(shelf, id)
		if not old then
			card.resize(latest ~= nil and latest.small)
			card.button.Activated:Connect(function()
				-- Tapping it again puts it away, where the panel covers the cards.
				picked = if picked == id and latest and latest.upright then nil else id
				message = ""
				refreshList()
			end)
			cards[id] = card
		end
		card.button.LayoutOrder = at
		card.button.Visible = true
		card.setCount(UiText.number(owned[id]))
		card.pick(id == picked)
		return old == nil
	end
	local fillCards = CardFill.create(showCard, function()
		return menu.isShown() and tab == "Parts"
	end, function(count: number)
		drawPictures(table.move(ids, 1, count, 1, {}))
	end)

	refreshList = function()
		ids = Inventory.stock(owned, kind, filters.filter())
		filters.show(kind, Inventory.choices(Inventory.stock(owned), kind, filters.filter()))
		shelf.Visible = not filters.isOpen()
		if picked and not table.find(ids, picked) then
			picked = nil
		end
		-- The panel at the right always has a part. An upright phone keeps the room for the cards.
		if not picked and not (latest and latest.upright) then
			picked = ids[1]
		end
		arrange()
		kinds.pick(kind)
		local pick = picked
		-- Choosing a filter is one question, so nothing else stands beside it.
		side.Visible = pick ~= nil and not filters.isOpen()
		if pick then
			refreshAbout(pick)
		end
		empty.Visible = #ids == 0 and not filters.isOpen()
		empty.Text = if loadFailed
			then "Your parts didn't load. Close this and try again."
			elseif filters.isOn() then "None of your parts match. Press CLEAR to see them all."
			elseif kind and countParts() > 0 then "You own no parts of this type"
			else "Loading your parts..."
		if menu.isShown() then
			kinds.draw()
		end
		local listed: { [string]: boolean } = {}
		for at, id in ids do
			listed[id] = true
			-- Those that are there already keep to the order while the rest come.
			local card = cards[id]
			if card then
				card.button.LayoutOrder = at
			end
		end
		for id, card in cards do
			if not listed[id] then
				card.button.Visible = false
			end
		end
		fillCards(ids)
	end

	local function refresh()
		for name, button in tabButtons do
			Ui.tint(button, if name == tab then "Picked" else "Plain")
		end
		local saved = mechs.count()
		partCount.Text = if tab == "Mechs"
			then `{saved} {if saved == 1 then "mech" else "mechs"}`
			else `{UiText.number(countParts())} parts`
		menu.window.title.Text = "Your parts"
		list.Visible = tab == "Parts"
		panel.Visible = tab == "Fuse"
		mechs.frame.Visible = tab == "Mechs"
		if tab == "Parts" then
			refreshList()
		elseif tab == "Fuse" then
			refreshFuse()
		else
			mechs.refresh()
		end
	end

	local function add(id: string, most: number)
		local more = math.min(most, (spares[id] or 0) - (used[id] or 0), Fusing.COUNT - total)
		if more > 0 then
			used[id] = (used[id] or 0) + more
			total += more
		end
	end
	-- Returns whether the parts arrived.
	local function load(): boolean
		local sent, spare, all = pcall(function()
			return askSpares:InvokeServer()
		end)
		local loaded = sent and type(spare) == "table" and type(all) == "table"
		if loaded then
			spares, owned = spare, all
		else
			message = "<b>Your parts didn't load. Close this and try again.</b>\n"
		end
		loadFailed = not loaded
		refresh()
		return loaded
	end
	local function openTab(name: string)
		if busy then
			return
		end
		tab = name
		message = ""
		clear()
		refresh()
		if name == "Mechs" then
			-- A controller's bumper gets its answer at once.
			task.spawn(mechs.load)
		end
	end

	for _, name in TABS do
		tabButtons[name].Activated:Connect(function()
			openTab(name)
		end)
	end
	pickKind = function(wanted: Parts.Kind?)
		kind, message = wanted, ""
		-- A type belongs to one kind.
		filters.dropType()
		shelf.CanvasPosition = Vector2.zero
		refreshList()
	end
	moreInfo.Activated:Connect(function()
		showsAll = not showsAll
		refreshList()
	end)
	sellOne.Activated:Connect(function()
		local id = picked
		if busy or not id then
			return
		end
		if not selling.press(id) then
			refreshList()
			-- This page only changes when it is told to.
			task.delay(PressTwice.SECONDS, function()
				if tab == "Parts" and not busy then
					refreshList()
				end
			end)
			return
		end
		busy = true
		local sent, worked, have, spare = pcall(function()
			return trade:InvokeServer("sell", id)
		end)
		busy = false
		if sent and worked == true and type(have) == "number" and type(spare) == "number" then
			owned[id], spares[id] = have, spare
			message = "<b>Sold one.</b>\n"
		else
			message = "<b>That didn't work. Try again.</b>\n"
		end
		refresh()
	end)
	fuseThese.Activated:Connect(function()
		local pick = picked
		if pick and canFuse(pick) then
			openTab("Fuse")
			setGrade(Parts.list[pick].grade)
			add(pick, 1)
			refresh()
		end
	end)

	for at = 1, mostRows do
		local source = Ui.row(panel, 10 + at)
		source.value.TextColor3 = Ui.colors.head
		sources[at] = source
		source.button.Activated:Connect(function()
			if froms[at] then
				add(froms[at], 1)
			end
			refresh()
		end)
		local choice = Ui.row(panel, TARGETS + at)
		targets[at] = choice
		choice.button.Activated:Connect(function()
			target = tos[at]
			panel.CanvasPosition = Vector2.zero
			refresh()
		end)
	end
	fillButton.Activated:Connect(function()
		for _, id in froms do
			add(id, extra(id) - (used[id] or 0))
		end
		refresh()
	end)
	clearButton.Activated:Connect(function()
		if not busy then
			clear()
			refresh()
		end
	end)
	gradeDown.Activated:Connect(function()
		setGrade((grade - 2) % fusable + 1)
		refresh()
	end)
	gradeUp.Activated:Connect(function()
		setGrade(grade % fusable + 1)
		refresh()
	end)
	fuseButton.Activated:Connect(function()
		local pick = target
		if busy or not pick then
			return
		end
		busy = true
		message = "<b>Fusing...</b>\n"
		refresh()
		local sent, problem = pcall(function()
			return askFuse:InvokeServer(pick, used)
		end)
		local isMade = sent and type(problem) ~= "string"
		if isMade then
			GameSounds.play("Fuse")
		end
		if not sent then
			message = "<b>That didn't work. Try again.</b>\n"
		elseif type(problem) == "string" then
			message = `<b>{UiText.escape(problem)}.</b>\n`
		else
			clear()
			-- The server ignores questions that come too close together.
			task.wait(0.5)
			-- The good news waits until the tabs work again, so the first tap after it counts.
			if load() then
				message = `<b>You made 1 {UiText.escape(Parts.list[pick].name)}!</b>\n`
			end
		end
		busy = false
		refresh()
	end)
	local function open()
		tab, picked, message = "Parts", nil, ""
		clear()
		menu.show()
		refresh()
		load()
	end
	menu.toggle.Activated:Connect(open)
	titles.Activated:Connect(function()
		menu.hide()
		TitlesScreen.open(open)
	end)
	Pad.onBack(menu.close, function()
		menu.hide()
	end)
	-- B leaves the choices of a filter first.
	Pad.steps(menu.window.frame, filters.close)
	Pad.tabs(menu.window.frame, function(step)
		openTab(TABS[PadPick.step(table.find(TABS, tab) or 1, step, #TABS)])
	end)
	while true do
		menu.update(true)
		-- The fusing page shows counts that change with every tap, and the list only changes when it is told to.
		-- The mechs page gets its price and its count a moment after it opens.
		if menu.isShown() and tab == "Fuse" then
			refreshFuse()
		elseif menu.isShown() and tab == "Mechs" then
			refresh()
		end
		task.wait(REFRESH_EVERY)
	end
end

return InventoryScreen
