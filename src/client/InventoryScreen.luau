--!strict
-- The parts window: every part the player owns as a grid of cards, with its kinds at the left and the picked part at
-- the right, as in Robocraft's inventory. A second tab fuses ten spare parts of one grade into one of the next, and
-- a third switches between saved mechs.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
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
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local KindColumn = require(script.Parent:WaitForChild("KindColumn"))
local MechList = require(script.Parent:WaitForChild("MechList"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local PartCard = require(script.Parent:WaitForChild("PartCard"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local TitlesScreen = require(script.Parent:WaitForChild("TitlesScreen"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local UiSounds = require(script.Parent:WaitForChild("UiSounds"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local InventoryScreen = {}

local REFRESH_EVERY = 0.2
-- How many cards get their 3D window in one frame. All of them at once froze the game for a player with every part.
local WINDOWS_A_FRAME = 8
local STEP_WIDTH = 48
-- Where the parts to make come in the fusing page, after every part that can go in.
local TARGETS = 1000
local TABS = { "Parts", "Fuse", "Mechs" }
-- The two pictures on the fusing page, in pixels, and how wide that page gets.
local FUSE_ART, FUSE_WIDTH = 96, 520
-- The picked part's panel, on a big screen and on a phone: the strip with its grade, its picture, its name, a number's
-- line and the buttons.
type Fit = { strip: number, art: number, name: number, text: number, stat: number, button: number, inset: number }
local BIG: Fit = { strip = 20, art = 170, name = 32, text = 15, stat = 24, button = 42, inset = 12 }
local SMALL: Fit = { strip = 16, art = 76, name = 20, text = 13, stat = 18, button = 32, inset = 8 }
-- Room in the heading for the window's name, and at the right for the number of parts and the close button.
local TITLE_WIDTH, COUNT_WIDTH, CLOSE_WIDTH = 136, 90, 60
-- The room of the TITLES button beside the close button.
local TITLES_WIDTH = 92
-- A window narrower than this has no room for the number of parts.
local COUNT_NEEDS = 640

function InventoryScreen.start()
	local askSpares = assert(ReplicatedStorage:WaitForChild("SpareParts", math.huge))
	local askFuse = assert(ReplicatedStorage:WaitForChild("FuseParts", math.huge))
	local trade = assert(ReplicatedStorage:WaitForChild("TradePart", math.huge))
	if not askSpares:IsA("RemoteFunction") or not askFuse:IsA("RemoteFunction") or not trade:IsA("RemoteFunction") then
		return
	end
	-- It fills the screen like the shop, over the hangar.
	local menu = HangarMenu.create("Inventory", 1, true, true)
	local header, body = menu.window.header, menu.window.body
	menu.panel.Visible = false
	menu.window.title.Text = "Your parts"
	menu.window.title.Size = UDim2.new(0, TITLE_WIDTH, 1, -2)
	local tabButtons = Ui.tabs(header, TABS)
	local tabRow = header:FindFirstChild("Tabs")
	-- A narrow screen leaves out the heading, so both tabs fit.
	local function layHeader(width: number)
		local start = if width < COUNT_NEEDS then 0 else TITLE_WIDTH
		menu.window.title.Visible = start > 0
		if tabRow and tabRow:IsA("ScrollingFrame") then
			tabRow.Position = UDim2.fromOffset(start, 0)
			tabRow.Size = UDim2.new(1, -start - CLOSE_WIDTH - TITLES_WIDTH, 1, -2)
			-- On the narrowest phones the tabs get a little smaller.
			Ui.fitTabs(tabButtons, width - start - CLOSE_WIDTH - TITLES_WIDTH)
		end
	end
	-- Titles are something the player has too, so their window opens from here.
	local titles = Ui.button(header, "Titles")
	titles.AnchorPoint = Vector2.new(1, 0.5)
	titles.Position = UDim2.new(1, -CLOSE_WIDTH, 0.5, -1)
	titles.Size = UDim2.fromOffset(TITLES_WIDTH - 8, 36)
	titles.TextSize = 16
	local partCount = Ui.label(header, "", 15)
	partCount.AnchorPoint = Vector2.new(1, 0)
	partCount.Position = UDim2.new(1, -CLOSE_WIDTH - TITLES_WIDTH - 8, 0, 0)
	partCount.Size = UDim2.new(0, COUNT_WIDTH, 1, -2)
	partCount.TextXAlignment = Enum.TextXAlignment.Right
	partCount.TextWrapped = false
	local list = Instance.new("Frame")
	list.Size = UDim2.fromScale(1, 1)
	list.BackgroundTransparency = 1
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
	local empty = Ui.label(list, "", 16, Ui.fonts.strong)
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
	Ui.pad(strip, 8, 0)
	local about = Ui.scroll(side, 4)
	local aboutPad = Instance.new("UIPadding")
	aboutPad.Parent = about
	local stage = Instance.new("Frame")
	stage.LayoutOrder = 1
	stage.BorderSizePixel = 0
	Ui.art(stage)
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
		stats[at] = Ui.stat(about, 2 + at)
	end
	local actions = Instance.new("Frame")
	actions.BackgroundTransparency = 1
	actions.LayoutOrder = 20
	actions.Parent = about
	local fuseThese = Ui.button(actions, "FUSE")
	Ui.tint(fuseThese, "Main")
	local sellOne = Ui.button(actions, "")
	local detail = Ui.label(about, "", BIG.text)
	detail.LayoutOrder = 21
	detail.Size = UDim2.new(1, 0, 0, 20)
	detail.RichText = true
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
		Ui.corner(art, 16)
		Ui.stroke(art)
		Ui.art(art)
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
	arrow.TextColor3 = Ui.colors.rust
	arrow.TextXAlignment = Enum.TextXAlignment.Center
	local toArt, toView, toMark = fuseArt(3)
	local info = Ui.card(panel, 2)
	local progress = Ui.bar(panel, Ui.colors.rust)
	progress.frame.Size = UDim2.new(1, 0, 0, 10)
	progress.frame.LayoutOrder = 3
	local fuseButton = Ui.button(panel, "", 4)
	fuseButton.Size = UDim2.new(1, 0, 0, 52)
	Ui.tint(fuseButton, "Main")
	local clearButton = Ui.button(panel, "TAKE THEM ALL OUT", 5)
	-- The grade, with a button on each side to step through them.
	local gradeRow = Instance.new("Frame")
	gradeRow.Size = UDim2.new(1, 0, 0, 40)
	gradeRow.BackgroundTransparency = 1
	gradeRow.LayoutOrder = 6
	gradeRow.Parent = panel
	local gradeDown = Ui.button(gradeRow, "<")
	gradeDown.Size = UDim2.new(0, STEP_WIDTH, 1, 0)
	local gradeUp = Ui.button(gradeRow, ">")
	gradeUp.AnchorPoint = Vector2.new(1, 0)
	gradeUp.Position = UDim2.fromScale(1, 0)
	gradeUp.Size = UDim2.new(0, STEP_WIDTH, 1, 0)
	local gradeName = Ui.label(gradeRow, "", 20, Ui.fonts.title)
	gradeName.Position = UDim2.fromOffset(STEP_WIDTH, 0)
	gradeName.Size = UDim2.new(1, -2 * STEP_WIDTH, 1, 0)
	gradeName.TextXAlignment = Enum.TextXAlignment.Center
	local fillButton = Ui.button(panel, "ADD AS MANY AS I CAN", 7)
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

	local function refreshFuse()
		local full = total == Fusing.COUNT
		local from, to = Grades.names[grade], Grades.names[grade + 1]
		local fromColor, toColor = Ui.gradeColor(grade), Ui.gradeColor(grade + 1)
		Ui.paintArt(fromArt, fromColor, Ui.tier(grade))
		Ui.paintArt(toArt, toColor, Ui.tier(grade + 1))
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
		local available = 0
		for _, id in froms do
			available += spares[id] or 0
		end
		info.Text = `{message}<b>{total} of {Fusing.COUNT}</b> {UiText.colored(`{from}-Grade`, fromColor:ToHex())} parts `
			.. `added.\n`
			.. (
				if full
					then `Pick the {UiText.colored(`{to}-Grade`, toColor:ToHex())} part to make.`
					elseif available == 0 then "Try another grade with the arrows below."
					else "Parts on your saved builds aren't listed."
			)
		progress.set(total / Fusing.COUNT, if full then Ui.colors.good else Ui.colors.rust)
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
			Ui.fillRow(row, Parts.list[id].name, `{used[id] or 0} of {have} added`, "+1")
		end
		sourceTitle.Visible = not full
		sourceTitle.Text = if available > 0 then "YOUR SPARE PARTS" else string.upper(`No spare {from}-Grade parts`)
		fillButton.Visible = not full and available > total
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

	-- Puts the pieces where the design has them for this screen.
	local latest: InventoryLayout.Layout? = nil
	local function fitAbout()
		local layout = latest
		local room = layout and layout.detail
		if not layout or not room then
			return
		end
		-- The panel is as tall as what is in it, up to the room it has.
		local fit = if layout.small then SMALL else BIG
		local rows = about:FindFirstChildOfClass("UIListLayout")
		local tall = fit.strip + fit.inset + (if rows then rows.AbsoluteContentSize.Y / TvScale.now() else room.h)
		side.Size = UDim2.fromOffset(room.w, math.min(tall, room.h))
	end
	local function arrange()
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
		shelf.Position = UDim2.fromOffset(layout.cards.x - 2, layout.cards.y - 2)
		shelf.Size = UDim2.fromOffset(layout.cards.w + 4, layout.cards.h + 4)
		empty.Position = UDim2.fromOffset(layout.cards.x, layout.cards.y)
		empty.Size = UDim2.fromOffset(layout.cards.w, 56)
		grid.CellSize = UDim2.fromOffset(layout.card.w, layout.card.h)
		grid.CellPadding = UDim2.fromOffset(layout.gap, layout.gap)
		for _, card in cards do
			card.resize(layout.small)
		end
		local room = layout.detail
		if room then
			side.Position = UDim2.fromOffset(room.x, room.y)
		end
		strip.Size = UDim2.new(1, 0, 0, fit.strip)
		strip.TextSize = fit.text
		about.Position = UDim2.fromOffset(0, fit.strip)
		about.Size = UDim2.new(1, 0, 1, -fit.strip)
		aboutPad.PaddingLeft, aboutPad.PaddingRight = UDim.new(0, fit.inset), UDim.new(0, fit.inset)
		aboutPad.PaddingBottom = UDim.new(0, fit.inset)
		stage.Size = UDim2.new(1, 0, 0, fit.art)
		partName.Size = UDim2.new(1, 0, 0, fit.name + 6)
		partName.TextSize = fit.name
		for _, stat in stats do
			stat.frame.Size = UDim2.new(1, 0, 0, fit.stat)
		end
		actions.Size = UDim2.new(1, 0, 0, fit.button + 4)
		detail.TextSize = fit.text
		partCount.Visible = size.X >= COUNT_NEEDS
		layHeader(size.X)
		fitAbout()
	end
	body:GetPropertyChangedSignal("AbsoluteSize"):Connect(arrange)
	local aboutRows = about:FindFirstChildOfClass("UIListLayout")
	if aboutRows then
		aboutRows:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(fitAbout)
	end

	local function refreshAbout(id: string)
		local part = Parts.list[id]
		local color = Ui.gradeColor(part.grade)
		strip.BackgroundColor3 = color
		-- "HoverPad" reads as two words.
		local job = string.gsub(Parts.jobs[id], "(%l)(%u)", "%1 %2")
		strip.Text = string.upper(`{Grades.names[part.grade]} · {job}`)
		Ui.paintArt(stage, color, Ui.tier(part.grade))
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
				stat.bar.set(bar.share, color)
			end
		end
		local have, spare = owned[id] or 0, spares[id] or 0
		local lines = PartInfo.lines(id)
		local price = PartPrices.sell(id)
		if price then
			table.insert(lines, `A spare one sells for {UiText.number(price)} Scrap`)
		end
		detail.Text = `{message}<b>You own {have}</b> ({spare} spare, {have - spare} on your saved builds)\n`
			.. table.concat(lines, "\n")
		-- Side by side, or the whole line for the only one.
		local fuses, sells = canFuse(id), spare > 0 and price ~= nil
		fuseThese.Visible, sellOne.Visible, actions.Visible = fuses, sells, fuses or sells
		fuseThese.Size = if sells then UDim2.new(0.5, -3, 1, -4) else UDim2.new(1, 0, 1, -4)
		sellOne.Position = if fuses then UDim2.new(0.5, 3, 0, 0) else UDim2.new()
		sellOne.Size = if fuses then UDim2.new(0.5, -3, 1, -4) else UDim2.new(1, 0, 1, -4)
		local fit = if latest and latest.small then SMALL else BIG
		fuseThese.TextSize, sellOne.TextSize = fit.text + 3, fit.text + 1
		sellOne.Text = `SELL · {UiText.number(price or 0)}`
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

	-- The cards that have their 3D window, and which round of building them is the latest.
	local drawn: { [string]: boolean } = {}
	local drawing = 0
	-- Builds the windows of the listed cards, a few each frame and those in view first. It stops when the parts are no
	-- longer on the screen, or the list changes and a new round takes over.
	local function drawCards(ids: { string })
		drawing += 1
		local this = drawing
		task.spawn(function()
			while this == drawing and tab == "Parts" and menu.isShown() do
				-- The player may scroll while this goes on, so each frame looks again for what is in view.
				local layout = latest
				local first = if layout
					then math.floor(shelf.CanvasPosition.Y / (layout.card.h + layout.gap)) * layout.columns
					else 0
				local made = 0
				for step = 0, #ids - 1 do
					local id = ids[(first + step) % #ids + 1]
					if not drawn[id] then
						drawn[id] = true
						cards[id].draw()
						made += 1
						if made == WINDOWS_A_FRAME then
							break
						end
					end
				end
				if made < WINDOWS_A_FRAME then
					return
				end
				RunService.Heartbeat:Wait()
			end
		end)
	end

	local function refreshList()
		local ids = Inventory.stock(owned, kind)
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
		side.Visible = pick ~= nil
		if pick then
			refreshAbout(pick)
		end
		empty.Visible = #ids == 0
		empty.Text = if loadFailed
			then "Your parts didn't load. Close this and try again."
			elseif kind and countParts() > 0 then "You own no parts of this type"
			else "Loading your parts..."
		if menu.isShown() then
			kinds.draw()
		end
		local listed: { [string]: boolean } = {}
		for at, id in ids do
			listed[id] = true
			local card = cards[id]
			if not card then
				card = PartCard.create(shelf, id)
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
			card.pick(id == pick)
		end
		for id, card in cards do
			if not listed[id] then
				card.button.Visible = false
			end
		end
		-- A hidden page doesn't build its 3D windows.
		drawCards(ids)
	end

	local function refresh()
		for name, button in tabButtons do
			Ui.tint(button, if name == tab then "Picked" else "Plain")
		end
		local saved = mechs.count()
		partCount.Text = if tab == "Mechs"
			then `{saved} {if saved == 1 then "mech" else "mechs"}`
			else `{UiText.number(countParts())} parts`
		menu.window.title.Text = if tab == "Mechs" then "Your mechs" else "Your parts"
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
		shelf.CanvasPosition = Vector2.zero
		refreshList()
	end
	sellOne.Activated:Connect(function()
		local id = picked
		if busy or not id then
			return
		end
		busy = true
		local sent, worked, have, spare = pcall(function()
			return trade:InvokeServer("sell", id)
		end)
		busy = false
		UiSounds.result(sent and worked == true)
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
		source.value.TextColor3 = Ui.colors.rust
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
			add(id, Fusing.COUNT)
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
		if not (isMade and GameSounds.play("Fuse")) then
			UiSounds.result(isMade)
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
