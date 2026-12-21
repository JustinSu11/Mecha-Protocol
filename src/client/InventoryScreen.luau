--!strict
-- The inventory window: every part the player owns, and a tab for fusing ten spare parts of one grade into one
-- part of the next.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Fusing = require(Shared:WaitForChild("Fusing"))
local Grades = require(Shared:WaitForChild("Grades"))
local Inventory = require(Shared:WaitForChild("Inventory"))
local PartInfo = require(Shared:WaitForChild("PartInfo"))
local Parts = require(Shared:WaitForChild("Parts"))
local UiText = require(Shared:WaitForChild("UiText"))
local StatBars = require(Shared:WaitForChild("StatBars"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local TitlesScreen = require(script.Parent:WaitForChild("TitlesScreen"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local InventoryScreen = {}

local REFRESH_EVERY = 0.2
local STEP_WIDTH = 48
local TABS = { "Parts", "Fuse" }
-- The types the list can be cut down to. A chip for all of them comes first.
local KINDS: { Parts.Kind } = { "Cpu", "Structure", "Movement", "Joint", "Arm", "Weapon", "Utility" }
local CHIPS_PER_ROW = 4
-- The big picture of the picked part, and the two pictures on the fusing page, in pixels.
local STAGE_HEIGHT, FUSE_ART = 150, 96

function InventoryScreen.start()
	local askSpares = assert(ReplicatedStorage:WaitForChild("SpareParts", math.huge))
	local askFuse = assert(ReplicatedStorage:WaitForChild("FuseParts", math.huge))
	if not askSpares:IsA("RemoteFunction") or not askFuse:IsA("RemoteFunction") then
		return
	end
	-- Wide, so the parts sit in a grid of cards with the picked one beside them.
	local menu = HangarMenu.create("Inventory", 1, true)
	local tabButtons = Ui.tabs(menu.window.body, TABS)
	-- Titles are something the player has too, so their window opens from here.
	local titles = Ui.button(menu.window.header, "Titles")
	titles.AnchorPoint = Vector2.new(1, 0.5)
	titles.Position = UDim2.new(1, -60, 0.5, -1)
	titles.Size = UDim2.fromOffset(84, 36)
	titles.TextSize = 16
	menu.window.title.Size -= UDim2.fromOffset(92, 0)
	local list = menu.panel
	local panel = Ui.scroll(menu.window.body, 6, 8)
	-- Taps between its buttons must not fire the mech's weapons.
	panel.Active = true
	for _, page in { list, panel } do
		page.Position = UDim2.fromOffset(0, Ui.TABS_HEIGHT)
		page.Size = UDim2.new(1, 0, 1, -Ui.TABS_HEIGHT)
	end

	local jobs: { string } = {}
	for job in Grades.parts do
		table.insert(jobs, job)
	end
	table.sort(jobs)
	-- The highest grade has nothing above it to become.
	local fusable = #Grades.names - 1

	local tab = "Parts"
	local owned: { [string]: number } = {}
	local spares: { [string]: number } = {}
	local message = ""

	-- The grid of parts, a card each with how many the player owns.
	local kind: Parts.Kind? = nil
	local picked: string? = nil
	local about, aboutCard = Ui.card(list, 1)
	Ui.section(list, "Type", 3)
	local kindGrid = Ui.grid(list, #KINDS + 1, CHIPS_PER_ROW, 4)
	local kindChips: { [string]: TextButton } = {}
	local listTitle = Ui.section(list, "Your parts", 5)
	local cardGrid = Ui.cards(list, 6)
	local cards: { [string]: Ui.Item } = {}
	-- The picked part, beside the grid: big, with its numbers and the way to fuse it.
	local side = Ui.scroll(menu.side, 8, 10)
	side.Active = true
	local stage = Instance.new("Frame")
	stage.Size = UDim2.new(1, 0, 0, STAGE_HEIGHT)
	stage.LayoutOrder = 1
	stage.BorderSizePixel = 0
	Ui.corner(stage, 14)
	Ui.stroke(stage)
	Ui.art(stage)
	stage.Parent = side
	local stageView = Ui.view(stage)
	stageView.Size = UDim2.fromScale(1, 1)
	stageView.ZIndex = 3
	local detail = Ui.card(side, 2)
	local stats: { Ui.Stat } = {}
	for at = 1, StatBars.MOST do
		stats[at] = Ui.stat(side, 2 + at)
	end
	local fuseThese = Ui.button(side, "", 20)
	fuseThese.Size = UDim2.new(1, 0, 0, 52)
	Ui.tint(fuseThese, "Main")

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
	local targetTitle = Ui.section(panel, "Pick the part to make", 49)
	local sources: { [string]: Ui.Row } = {}
	local targets: { [string]: Ui.Row } = {}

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
		for _, job in jobs do
			available += spares[from .. job] or 0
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
		for job, row in sources do
			local id = from .. job
			local have = spares[id] or 0
			row.button.Visible = not full and have > 0
			row.stripe.BackgroundColor3 = fromColor
			Ui.fillRow(row, Parts.list[id].name, `{used[id] or 0} of {have} added`, "+1")
		end
		sourceTitle.Visible = not full
		sourceTitle.Text = if available > 0 then "YOUR SPARE PARTS" else string.upper(`No spare {from}-Grade parts`)
		fillButton.Visible = not full and available > total
		targetTitle.Visible = full
		for job, row in targets do
			local id = to .. job
			row.button.Visible = full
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

	local function refreshList()
		local ids = Inventory.stock(owned, kind)
		local pick = picked
		if pick and not table.find(ids, pick) then
			pick, picked = nil, nil
		end
		local count, kinds = 0, 0
		for id, have in owned do
			if Parts.list[id] and have > 0 then
				count += have
				kinds += 1
			end
		end
		about.Text = `{message}<b>{UiText.number(count)} parts</b> of {kinds} kinds. Tap one to see what it does.\n`
			.. `A spare part is one no saved build needs. {Fusing.COUNT} spares of one grade fuse into `
			.. `1 part of the next.`
		aboutCard.Visible = pick == nil or message ~= ""
		menu.split(pick ~= nil, true)
		if pick then
			local part = Parts.list[pick]
			local color = Ui.gradeColor(part.grade)
			Ui.paintArt(stage, color, Ui.tier(part.grade))
			if menu.isShown() then
				PartPreview.part(stageView, pick)
			end
			local lines = PartInfo.lines(pick)
			lines[1] = UiText.colored(lines[1], color:ToHex())
			local have, spare = owned[pick] or 0, spares[pick] or 0
			detail.Text = `<font size="22"><b>{UiText.colored(UiText.escape(part.name), color:ToHex())}</b></font>\n`
				.. table.concat(lines, "\n")
				.. `\n<b>You own {have}.</b> {spare} spare, {have - spare} on your saved builds.`
			fuseThese.Text = string.upper(`Fuse {Grades.names[part.grade]}-Grade parts`)
		end
		local bars = if pick then StatBars.of(pick) else {}
		for at, stat in stats do
			local bar = bars[at]
			stat.frame.Visible = bar ~= nil
			if bar and pick then
				stat.name.Text = string.upper(bar.name)
				stat.value.Text = PartInfo.number(bar.value)
				stat.bar.set(bar.share, Ui.gradeColor(Parts.list[pick].grade))
			end
		end
		fuseThese.Visible = pick ~= nil and canFuse(pick)
		for name, chip in kindChips do
			Ui.tint(chip, if name == (kind or "All") then "Picked" else "Plain")
		end
		listTitle.Text = if #ids > 0
			then "YOUR PARTS"
			elseif kind then "YOU OWN NO PARTS OF THIS TYPE"
			else "YOUR PARTS HAVEN'T LOADED YET"
		for _, card in cards do
			card.button.Visible = false
		end
		for at, id in ids do
			local card = cards[id]
			if not card then
				local made = Ui.item(cardGrid, 0)
				made.tag.Visible = true
				made.button.Activated:Connect(function()
					picked = if picked == id then nil else id
					message = ""
					refreshList()
				end)
				cards[id] = made
				card = made
			end
			local part = Parts.list[id]
			card.button.LayoutOrder = at
			card.button.Visible = true
			-- A hidden page doesn't build its 3D windows.
			if menu.isShown() then
				PartPreview.part(card.view, id)
			end
			Ui.grade(card, part.grade)
			card.name.Text = part.name
			card.detail.Text = PartInfo.short(id)
			card.tag.Text = `x{owned[id]}`
			local spare = spares[id] or 0
			card.price.Text = `{spare} spare`
			card.price.TextColor3 = Ui.colors.dim
			Ui.pickItem(card, id == pick)
		end
	end

	local function refresh()
		for name, button in tabButtons do
			Ui.tint(button, if name == tab then "Picked" else "Plain")
		end
		list.Visible = tab == "Parts"
		panel.Visible = tab == "Fuse"
		if tab == "Parts" then
			refreshList()
		else
			menu.split(false)
			refreshFuse()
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
	end

	for _, name in TABS do
		tabButtons[name].Activated:Connect(function()
			openTab(name)
		end)
	end
	local function addChip(name: string, order: number, shows: Parts.Kind?)
		local chip = Ui.button(kindGrid, string.upper(name), order)
		chip.TextSize = 14
		kindChips[name] = chip
		chip.Activated:Connect(function()
			kind = shows
			refreshList()
		end)
	end
	addChip("All", 0, nil)
	for order, name in KINDS do
		addChip(name, order, name)
	end
	fuseThese.Activated:Connect(function()
		local pick = picked
		if pick and canFuse(pick) then
			openTab("Fuse")
			grade = Parts.list[pick].grade
			add(pick, 1)
			refresh()
		end
	end)

	for order, job in jobs do
		local source = Ui.row(panel, 10 + order)
		source.value.TextColor3 = Ui.colors.rust
		sources[job] = source
		source.button.Activated:Connect(function()
			add(Grades.names[grade] .. job, 1)
			refresh()
		end)
		local choice = Ui.row(panel, 50 + order)
		targets[job] = choice
		choice.button.Activated:Connect(function()
			target = Grades.names[grade + 1] .. job
			panel.CanvasPosition = Vector2.zero
			refresh()
		end)
	end
	fillButton.Activated:Connect(function()
		for _, job in jobs do
			add(Grades.names[grade] .. job, Fusing.COUNT)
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
		grade = (grade - 2) % fusable + 1
		refresh()
	end)
	gradeUp.Activated:Connect(function()
		grade = grade % fusable + 1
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
	menu.close.Activated:Connect(function()
		menu.hide()
	end)
	while true do
		menu.update(true)
		-- The fusing page shows counts that change with every tap, and the list only changes when it is told to.
		if menu.isShown() and tab == "Fuse" then
			refreshFuse()
		end
		task.wait(REFRESH_EVERY)
	end
end

return InventoryScreen
